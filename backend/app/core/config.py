"""
核心配置模块
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置"""
    
    # API配置
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Scholar IR System"
    
    # Grobid配置
    GROBID_HOST: str = "localhost"
    GROBID_PORT: int = 8070
    
    # Elasticsearch配置
    ELASTICSEARCH_HOST: str = "localhost"
    ELASTICSEARCH_PORT: int = 9200
    ELASTICSEARCH_INDEX: str = "scholar_papers"
    
    # 数据路径
    PDF_DATA_PATH: str = "/workspace/data/pdfs"
    PARSED_DATA_PATH: str = "/workspace/data/parsed"
    
    # 分页配置
    DEFAULT_PAGE_SIZE: int = 10
    MAX_PAGE_SIZE: int = 100
    
    class Config:
        case_sensitive = True
        env_file = ".env"


settings = Settings()
