#!/usr/bin/env python3
"""
PDF批量处理脚本
使用Grobid解析PDF文件并索引到Elasticsearch
"""
import sys
import os
import logging
from pathlib import Path

# 添加父目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'backend'))

from app.services.grobid import GrobidClient
from app.services.indexer import ElasticsearchIndexer
from app.core.config import settings

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def main():
    """主函数"""
    logger.info("=" * 60)
    logger.info("学术论文检索系统 - PDF批量处理工具")
    logger.info("=" * 60)
    
    # 检查PDF目录
    pdf_dir = settings.PDF_DATA_PATH
    if not os.path.exists(pdf_dir):
        logger.error(f"PDF目录不存在: {pdf_dir}")
        logger.info(f"请将PDF文件放入目录: {pdf_dir}")
        return
    
    pdf_files = list(Path(pdf_dir).glob('*.pdf'))
    if not pdf_files:
        logger.error(f"PDF目录为空: {pdf_dir}")
        logger.info("请先下载PDF文件并放入该目录")
        return
    
    logger.info(f"找到 {len(pdf_files)} 个PDF文件")
    
    # 初始化服务
    logger.info("初始化Grobid客户端...")
    grobid = GrobidClient()
    
    # 检查Grobid服务
    if not grobid.check_service():
        logger.error("Grobid服务不可用，请确保Docker容器正在运行")
        logger.info("运行命令: docker-compose up -d grobid")
        return
    
    logger.info("初始化Elasticsearch索引器...")
    indexer = ElasticsearchIndexer()
    
    # 检查Elasticsearch服务
    if not indexer.check_service():
        logger.error("Elasticsearch服务不可用，请确保Docker容器正在运行")
        logger.info("运行命令: docker-compose up -d elasticsearch")
        return
    
    # 创建索引
    logger.info("创建Elasticsearch索引...")
    if not indexer.create_index(force=False):
        logger.warning("索引已存在或创建失败")
        response = input("是否重建索引？(y/n): ")
        if response.lower() == 'y':
            indexer.create_index(force=True)
    
    # 批量处理PDF
    logger.info("=" * 60)
    logger.info("开始批量处理PDF文件...")
    logger.info("=" * 60)
    
    papers = grobid.batch_process_pdfs(pdf_dir)
    
    if not papers:
        logger.error("没有成功解析任何PDF文件")
        return
    
    # 批量索引
    logger.info("=" * 60)
    logger.info("开始批量索引文档...")
    logger.info("=" * 60)
    
    stats = indexer.bulk_index_papers(papers)
    
    # 显示统计信息
    logger.info("=" * 60)
    logger.info("处理完成！")
    logger.info("=" * 60)
    logger.info(f"总文件数: {stats['total']}")
    logger.info(f"成功索引: {stats['success']}")
    logger.info(f"失败数量: {stats['failed']}")
    
    # 显示索引统计
    index_stats = indexer.get_index_stats()
    logger.info(f"索引名称: {index_stats.get('index_name')}")
    logger.info(f"文档总数: {index_stats.get('doc_count')}")
    logger.info(f"索引大小: {index_stats.get('size_in_bytes', 0) / 1024 / 1024:.2f} MB")
    
    logger.info("=" * 60)
    logger.info("现在可以启动Web服务进行搜索了！")
    logger.info("运行命令: docker-compose up -d backend frontend")
    logger.info("访问地址: http://localhost:3000")
    logger.info("=" * 60)


if __name__ == "__main__":
    main()
