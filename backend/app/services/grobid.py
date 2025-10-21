"""
Grobid PDF解析服务
"""
import os
import requests
from typing import Optional, Dict, Any
from lxml import etree
from bs4 import BeautifulSoup
import logging
from pathlib import Path

from app.core.config import settings
from app.models.paper import Paper, Author, Affiliation

logger = logging.getLogger(__name__)


class GrobidClient:
    """Grobid客户端"""
    
    def __init__(self, host: str = None, port: int = None):
        self.host = host or settings.GROBID_HOST
        self.port = port or settings.GROBID_PORT
        self.base_url = f"http://{self.host}:{self.port}/api"
        
    def process_pdf(self, pdf_path: str, save_xml: bool = True) -> Optional[Paper]:
        """
        处理单个PDF文件
        
        Args:
            pdf_path: PDF文件路径
            save_xml: 是否保存XML结果
            
        Returns:
            Paper对象或None
        """
        try:
            # 调用Grobid API
            with open(pdf_path, 'rb') as pdf_file:
                files = {'input': pdf_file}
                response = requests.post(
                    f"{self.base_url}/processFulltextDocument",
                    files=files,
                    timeout=300
                )
                
            if response.status_code != 200:
                logger.error(f"Grobid API返回错误: {response.status_code}")
                return None
                
            xml_content = response.text
            
            # 保存XML文件
            if save_xml:
                xml_path = self._save_xml(pdf_path, xml_content)
            else:
                xml_path = None
                
            # 解析XML并构建Paper对象
            paper = self._parse_tei_xml(xml_content)
            paper.pdf_path = pdf_path
            paper.xml_path = xml_path
            
            return paper
            
        except Exception as e:
            logger.error(f"处理PDF文件失败 {pdf_path}: {str(e)}")
            return None
    
    def _save_xml(self, pdf_path: str, xml_content: str) -> str:
        """保存XML文件"""
        pdf_name = Path(pdf_path).stem
        xml_path = os.path.join(settings.PARSED_DATA_PATH, f"{pdf_name}.xml")
        
        os.makedirs(settings.PARSED_DATA_PATH, exist_ok=True)
        with open(xml_path, 'w', encoding='utf-8') as f:
            f.write(xml_content)
            
        return xml_path
    
    def _parse_tei_xml(self, xml_content: str) -> Paper:
        """
        解析TEI-XML格式的Grobid输出
        
        TEI (Text Encoding Initiative) 是学术文献的标准XML格式
        """
        soup = BeautifulSoup(xml_content, 'lxml-xml')
        
        # 提取标题
        title_elem = soup.find('title', {'type': 'main'})
        title = title_elem.get_text(strip=True) if title_elem else "Unknown Title"
        
        # 提取作者
        authors = self._extract_authors(soup)
        
        # 提取机构
        affiliations = self._extract_affiliations(soup)
        
        # 提取日期
        date_elem = soup.find('date', {'type': 'published'})
        date = date_elem.get('when') if date_elem else None
        year = None
        if date:
            try:
                year = int(date.split('-')[0])
            except:
                pass
        
        # 提取摘要
        abstract_elem = soup.find('abstract')
        abstract = abstract_elem.get_text(strip=True) if abstract_elem else None
        
        # 提取全文
        body_elem = soup.find('body')
        fulltext = body_elem.get_text(separator=' ', strip=True) if body_elem else None
        
        # 提取关键词
        keywords = []
        for keyword in soup.find_all('term'):
            keywords.append(keyword.get_text(strip=True))
        
        # 统计引用数量
        references = soup.find_all('biblStruct')
        references_count = len(references) if references else 0
        
        return Paper(
            title=title,
            authors=authors,
            affiliations=affiliations,
            date=date,
            year=year,
            abstract=abstract,
            fulltext=fulltext,
            keywords=keywords,
            references_count=references_count
        )
    
    def _extract_authors(self, soup: BeautifulSoup) -> list:
        """提取作者信息"""
        authors = []
        
        for author_elem in soup.find_all('author'):
            persName = author_elem.find('persName')
            if not persName:
                continue
                
            first_name = persName.find('forename', {'type': 'first'})
            first_name = first_name.get_text(strip=True) if first_name else ""
            
            middle_name = persName.find('forename', {'type': 'middle'})
            middle_name = middle_name.get_text(strip=True) if middle_name else ""
            
            last_name = persName.find('surname')
            last_name = last_name.get_text(strip=True) if last_name else ""
            
            full_name = f"{first_name} {middle_name} {last_name}".strip()
            
            # 提取邮箱
            email_elem = author_elem.find('email')
            email = email_elem.get_text(strip=True) if email_elem else None
            
            # 提取机构
            affiliation = None
            affiliation_elem = author_elem.find('affiliation')
            if affiliation_elem:
                org_elem = affiliation_elem.find('orgName')
                if org_elem:
                    affiliation = org_elem.get_text(strip=True)
            
            authors.append(Author(
                first_name=first_name,
                middle_name=middle_name,
                last_name=last_name,
                full_name=full_name,
                email=email,
                affiliation=affiliation
            ))
        
        return authors
    
    def _extract_affiliations(self, soup: BeautifulSoup) -> list:
        """提取机构信息"""
        affiliations = []
        
        for aff_elem in soup.find_all('affiliation'):
            institution = None
            department = None
            address = None
            country = None
            
            org_elem = aff_elem.find('orgName', {'type': 'institution'})
            if org_elem:
                institution = org_elem.get_text(strip=True)
            
            dept_elem = aff_elem.find('orgName', {'type': 'department'})
            if dept_elem:
                department = dept_elem.get_text(strip=True)
            
            address_elem = aff_elem.find('address')
            if address_elem:
                address = address_elem.get_text(strip=True)
                country_elem = address_elem.find('country')
                if country_elem:
                    country = country_elem.get_text(strip=True)
            
            if institution or department or address:
                affiliations.append(Affiliation(
                    institution=institution,
                    department=department,
                    address=address,
                    country=country
                ))
        
        return affiliations
    
    def batch_process_pdfs(self, pdf_dir: str) -> list:
        """
        批量处理PDF文件
        
        Args:
            pdf_dir: PDF文件目录
            
        Returns:
            Paper对象列表
        """
        papers = []
        pdf_files = list(Path(pdf_dir).glob('*.pdf'))
        
        logger.info(f"开始批量处理 {len(pdf_files)} 个PDF文件...")
        
        for idx, pdf_path in enumerate(pdf_files, 1):
            logger.info(f"处理进度: {idx}/{len(pdf_files)} - {pdf_path.name}")
            
            paper = self.process_pdf(str(pdf_path))
            if paper:
                papers.append(paper)
            else:
                logger.warning(f"跳过文件: {pdf_path.name}")
        
        logger.info(f"批量处理完成，成功解析 {len(papers)} 个文档")
        return papers
    
    def check_service(self) -> bool:
        """检查Grobid服务是否可用"""
        try:
            response = requests.get(f"http://{self.host}:{self.port}/api/version", timeout=5)
            if response.status_code == 200:
                logger.info(f"Grobid服务运行正常: {response.text}")
                return True
            return False
        except Exception as e:
            logger.error(f"Grobid服务不可用: {str(e)}")
            return False
