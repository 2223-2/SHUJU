"""
Elasticsearch索引服务
"""
from elasticsearch import Elasticsearch, helpers
from typing import List, Dict, Any
import logging
from datetime import datetime

from app.core.config import settings
from app.models.paper import Paper

logger = logging.getLogger(__name__)


class ElasticsearchIndexer:
    """Elasticsearch索引管理器"""
    
    def __init__(self, host: str = None, port: int = None):
        self.host = host or settings.ELASTICSEARCH_HOST
        self.port = port or settings.ELASTICSEARCH_PORT
        self.index_name = settings.ELASTICSEARCH_INDEX
        
        # 连接Elasticsearch
        self.es = Elasticsearch([f"http://{self.host}:{self.port}"])
        
    def create_index(self, force: bool = False) -> bool:
        """
        创建索引
        
        Args:
            force: 是否强制重建索引（删除已存在的）
            
        Returns:
            成功返回True
        """
        try:
            # 检查索引是否存在
            if self.es.indices.exists(index=self.index_name):
                if force:
                    logger.info(f"删除已存在的索引: {self.index_name}")
                    self.es.indices.delete(index=self.index_name)
                else:
                    logger.info(f"索引已存在: {self.index_name}")
                    return True
            
            # 定义索引映射（Mapping）
            # 基于学术IR最佳实践设计
            mapping = {
                "settings": {
                    "number_of_shards": 1,
                    "number_of_replicas": 0,
                    "analysis": {
                        "analyzer": {
                            # 自定义中英文混合分词器
                            "mixed_analyzer": {
                                "type": "custom",
                                "tokenizer": "standard",
                                "filter": ["lowercase", "stop", "snowball"]
                            }
                        }
                    }
                },
                "mappings": {
                    "properties": {
                        "title": {
                            "type": "text",
                            "analyzer": "mixed_analyzer",
                            "fields": {
                                "keyword": {"type": "keyword"}
                            }
                        },
                        "authors": {
                            "type": "nested",
                            "properties": {
                                "full_name": {
                                    "type": "text",
                                    "analyzer": "mixed_analyzer",
                                    "fields": {
                                        "keyword": {"type": "keyword"}
                                    }
                                },
                                "first_name": {"type": "text"},
                                "last_name": {"type": "text"},
                                "affiliation": {"type": "text"},
                                "email": {"type": "keyword"}
                            }
                        },
                        "affiliations": {
                            "type": "nested",
                            "properties": {
                                "institution": {
                                    "type": "text",
                                    "analyzer": "mixed_analyzer"
                                },
                                "department": {"type": "text"},
                                "address": {"type": "text"},
                                "country": {"type": "keyword"}
                            }
                        },
                        "date": {"type": "date", "format": "yyyy-MM-dd||yyyy"},
                        "year": {"type": "integer"},
                        "abstract": {
                            "type": "text",
                            "analyzer": "mixed_analyzer"
                        },
                        "fulltext": {
                            "type": "text",
                            "analyzer": "mixed_analyzer"
                        },
                        "keywords": {
                            "type": "keyword"
                        },
                        "references_count": {"type": "integer"},
                        "pdf_path": {"type": "keyword"},
                        "xml_path": {"type": "keyword"},
                        "indexed_at": {"type": "date"}
                    }
                }
            }
            
            # 创建索引
            self.es.indices.create(index=self.index_name, body=mapping)
            logger.info(f"成功创建索引: {self.index_name}")
            return True
            
        except Exception as e:
            logger.error(f"创建索引失败: {str(e)}")
            return False
    
    def index_paper(self, paper: Paper) -> bool:
        """
        索引单个论文
        
        Args:
            paper: Paper对象
            
        Returns:
            成功返回True
        """
        try:
            # 准备文档
            doc = self._paper_to_doc(paper)
            
            # 索引文档
            response = self.es.index(
                index=self.index_name,
                body=doc,
                refresh=True
            )
            
            logger.debug(f"索引文档成功: {paper.title}")
            return True
            
        except Exception as e:
            logger.error(f"索引文档失败: {str(e)}")
            return False
    
    def bulk_index_papers(self, papers: List[Paper]) -> Dict[str, int]:
        """
        批量索引论文
        
        Args:
            papers: Paper对象列表
            
        Returns:
            统计信息字典
        """
        try:
            logger.info(f"开始批量索引 {len(papers)} 个文档...")
            
            # 准备批量索引数据
            actions = []
            for paper in papers:
                doc = self._paper_to_doc(paper)
                action = {
                    "_index": self.index_name,
                    "_source": doc
                }
                actions.append(action)
            
            # 执行批量索引
            success, failed = helpers.bulk(
                self.es,
                actions,
                raise_on_error=False,
                stats_only=False
            )
            
            # 刷新索引
            self.es.indices.refresh(index=self.index_name)
            
            logger.info(f"批量索引完成: 成功 {success} 个, 失败 {len(failed)} 个")
            
            return {
                "success": success,
                "failed": len(failed),
                "total": len(papers)
            }
            
        except Exception as e:
            logger.error(f"批量索引失败: {str(e)}")
            return {"success": 0, "failed": len(papers), "total": len(papers)}
    
    def _paper_to_doc(self, paper: Paper) -> dict:
        """将Paper对象转换为Elasticsearch文档"""
        doc = {
            "title": paper.title,
            "authors": [author.model_dump() for author in paper.authors],
            "affiliations": [aff.model_dump() for aff in paper.affiliations],
            "date": paper.date,
            "year": paper.year,
            "abstract": paper.abstract,
            "fulltext": paper.fulltext,
            "keywords": paper.keywords,
            "references_count": paper.references_count,
            "pdf_path": paper.pdf_path,
            "xml_path": paper.xml_path,
            "indexed_at": datetime.now().isoformat()
        }
        return doc
    
    def get_index_stats(self) -> dict:
        """获取索引统计信息"""
        try:
            stats = self.es.indices.stats(index=self.index_name)
            count = self.es.count(index=self.index_name)
            
            return {
                "index_name": self.index_name,
                "doc_count": count['count'],
                "size_in_bytes": stats['indices'][self.index_name]['total']['store']['size_in_bytes'],
                "status": "healthy"
            }
        except Exception as e:
            logger.error(f"获取索引统计失败: {str(e)}")
            return {"status": "error", "message": str(e)}
    
    def check_service(self) -> bool:
        """检查Elasticsearch服务是否可用"""
        try:
            info = self.es.info()
            logger.info(f"Elasticsearch版本: {info['version']['number']}")
            return True
        except Exception as e:
            logger.error(f"Elasticsearch服务不可用: {str(e)}")
            return False
