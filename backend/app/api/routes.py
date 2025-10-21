"""
FastAPI路由定义
"""
from fastapi import APIRouter, HTTPException, Query, UploadFile, File
from typing import List, Optional
import logging

from app.models.paper import SearchRequest, SearchResponse
from app.services.grobid import GrobidClient
from app.services.indexer import ElasticsearchIndexer
from app.services.searcher import ElasticsearchSearcher

logger = logging.getLogger(__name__)

router = APIRouter()

# 初始化服务
grobid_client = GrobidClient()
indexer = ElasticsearchIndexer()
searcher = ElasticsearchSearcher()


@router.get("/")
async def root():
    """根路径"""
    return {
        "message": "Scholar IR System API",
        "version": "1.0.0",
        "endpoints": {
            "search": "/api/v1/search",
            "statistics": "/api/v1/statistics",
            "paper": "/api/v1/paper/{id}"
        }
    }


@router.post("/search", response_model=SearchResponse)
async def search_papers(request: SearchRequest):
    """
    搜索论文
    
    支持多字段查询、过滤、分页等功能
    """
    try:
        response = searcher.search(request)
        return response
    except Exception as e:
        logger.error(f"搜索失败: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search/title")
async def search_by_title(
    q: str = Query(..., description="标题关键词"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量")
):
    """按标题搜索"""
    try:
        response = searcher.search_by_title(q, page, page_size)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search/author")
async def search_by_author(
    q: str = Query(..., description="作者名称"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量")
):
    """按作者搜索"""
    try:
        response = searcher.search_by_author(q, page, page_size)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search/affiliation")
async def search_by_affiliation(
    q: str = Query(..., description="机构名称"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量")
):
    """按机构搜索"""
    try:
        response = searcher.search_by_affiliation(q, page, page_size)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/paper/{paper_id}")
async def get_paper(paper_id: str):
    """获取论文详情"""
    try:
        paper = searcher.get_paper_by_id(paper_id)
        if not paper:
            raise HTTPException(status_code=404, detail="论文不存在")
        return paper
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/statistics")
async def get_statistics():
    """获取统计信息"""
    try:
        stats = searcher.get_statistics()
        index_stats = indexer.get_index_stats()
        
        return {
            **stats,
            "index_info": index_stats
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """健康检查"""
    try:
        grobid_ok = grobid_client.check_service()
        es_ok = indexer.check_service()
        
        return {
            "status": "healthy" if (grobid_ok and es_ok) else "degraded",
            "services": {
                "grobid": "ok" if grobid_ok else "error",
                "elasticsearch": "ok" if es_ok else "error"
            }
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }


@router.post("/admin/rebuild-index")
async def rebuild_index():
    """重建索引（管理员功能）"""
    try:
        success = indexer.create_index(force=True)
        if success:
            return {"message": "索引重建成功"}
        else:
            raise HTTPException(status_code=500, detail="索引重建失败")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
