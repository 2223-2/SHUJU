"""
论文数据模型
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class Author(BaseModel):
    """作者模型"""
    first_name: Optional[str] = None
    middle_name: Optional[str] = None
    last_name: Optional[str] = None
    full_name: str
    affiliation: Optional[str] = None
    email: Optional[str] = None


class Affiliation(BaseModel):
    """机构模型"""
    institution: Optional[str] = None
    department: Optional[str] = None
    address: Optional[str] = None
    country: Optional[str] = None


class Paper(BaseModel):
    """论文完整模型"""
    # 基础信息
    id: Optional[str] = None
    title: str
    
    # 作者信息
    authors: List[Author] = Field(default_factory=list)
    
    # 机构信息
    affiliations: List[Affiliation] = Field(default_factory=list)
    
    # 日期信息
    date: Optional[str] = None
    year: Optional[int] = None
    
    # 内容信息
    abstract: Optional[str] = None
    fulltext: Optional[str] = None
    
    # 其他元数据
    keywords: List[str] = Field(default_factory=list)
    references_count: Optional[int] = None
    
    # 文件信息
    pdf_path: Optional[str] = None
    xml_path: Optional[str] = None
    
    # 索引信息
    indexed_at: Optional[datetime] = None


class PaperSearchResult(BaseModel):
    """搜索结果模型"""
    id: str
    title: str
    authors: List[str] = Field(default_factory=list)
    affiliations: List[str] = Field(default_factory=list)
    date: Optional[str] = None
    abstract: Optional[str] = None
    score: float
    highlights: dict = Field(default_factory=dict)


class SearchRequest(BaseModel):
    """搜索请求模型"""
    query: str
    fields: List[str] = Field(default=["title", "authors", "abstract", "fulltext"])
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=10, ge=1, le=100)
    
    # 高级搜索参数
    year_from: Optional[int] = None
    year_to: Optional[int] = None
    author_filter: Optional[str] = None


class SearchResponse(BaseModel):
    """搜索响应模型"""
    total: int
    page: int
    page_size: int
    results: List[PaperSearchResult]
    took: float  # 查询耗时（毫秒）
