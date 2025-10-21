"""
Elasticsearch搜索服务
基于学术IR顶刊的最佳实践
"""
from elasticsearch import Elasticsearch
from typing import List, Dict, Any
import logging
import time

from app.core.config import settings
from app.models.paper import SearchRequest, SearchResponse, PaperSearchResult

logger = logging.getLogger(__name__)


class ElasticsearchSearcher:
    """Elasticsearch搜索引擎"""
    
    def __init__(self, host: str = None, port: int = None):
        self.host = host or settings.ELASTICSEARCH_HOST
        self.port = port or settings.ELASTICSEARCH_PORT
        self.index_name = settings.ELASTICSEARCH_INDEX
        
        # 连接Elasticsearch
        self.es = Elasticsearch([f"http://{self.host}:{self.port}"])
    
    def search(self, request: SearchRequest) -> SearchResponse:
        """
        执行搜索
        
        采用多字段查询 + BM25排序算法（IR领域标准）
        
        Args:
            request: 搜索请求
            
        Returns:
            搜索响应
        """
        start_time = time.time()
        
        try:
            # 构建查询DSL
            query = self._build_query(request)
            
            # 计算分页参数
            from_index = (request.page - 1) * request.page_size
            
            # 执行搜索
            response = self.es.search(
                index=self.index_name,
                body={
                    "query": query,
                    "from": from_index,
                    "size": request.page_size,
                    "highlight": {
                        "fields": {
                            "title": {},
                            "abstract": {},
                            "fulltext": {
                                "fragment_size": 150,
                                "number_of_fragments": 3
                            }
                        },
                        "pre_tags": ["<em>"],
                        "post_tags": ["</em>"]
                    },
                    # 指定返回字段，减少网络传输
                    "_source": [
                        "title", "authors", "affiliations", 
                        "date", "year", "abstract"
                    ]
                }
            )
            
            # 解析结果
            results = self._parse_results(response)
            
            # 计算耗时
            took = (time.time() - start_time) * 1000  # 转换为毫秒
            
            return SearchResponse(
                total=response['hits']['total']['value'],
                page=request.page,
                page_size=request.page_size,
                results=results,
                took=took
            )
            
        except Exception as e:
            logger.error(f"搜索失败: {str(e)}")
            return SearchResponse(
                total=0,
                page=request.page,
                page_size=request.page_size,
                results=[],
                took=0
            )
    
    def _build_query(self, request: SearchRequest) -> dict:
        """
        构建Elasticsearch查询DSL
        
        使用multi_match查询实现多字段检索
        """
        must_clauses = []
        
        # 主查询：多字段匹配
        if request.query:
            # 根据不同字段设置不同权重（boost）
            # 基于学术文献检索的经验值
            field_boosts = {
                "title": 3.0,           # 标题权重最高
                "abstract": 2.0,        # 摘要次之
                "authors.full_name": 1.5,  # 作者名
                "fulltext": 1.0         # 全文基准权重
            }
            
            # 只查询请求中指定的字段
            search_fields = []
            for field in request.fields:
                if field in field_boosts:
                    search_fields.append(f"{field}^{field_boosts[field]}")
                else:
                    search_fields.append(field)
            
            must_clauses.append({
                "multi_match": {
                    "query": request.query,
                    "fields": search_fields,
                    "type": "best_fields",  # 使用BM25算法
                    "operator": "or",
                    "fuzziness": "AUTO"  # 自动模糊匹配，提高召回率
                }
            })
        
        # 过滤条件：年份范围
        filter_clauses = []
        if request.year_from or request.year_to:
            year_range = {}
            if request.year_from:
                year_range["gte"] = request.year_from
            if request.year_to:
                year_range["lte"] = request.year_to
            
            filter_clauses.append({
                "range": {
                    "year": year_range
                }
            })
        
        # 过滤条件：作者过滤
        if request.author_filter:
            filter_clauses.append({
                "nested": {
                    "path": "authors",
                    "query": {
                        "match": {
                            "authors.full_name": request.author_filter
                        }
                    }
                }
            })
        
        # 组合查询
        if not must_clauses and not filter_clauses:
            # 如果没有任何条件，返回所有文档
            return {"match_all": {}}
        
        bool_query = {}
        if must_clauses:
            bool_query["must"] = must_clauses
        if filter_clauses:
            bool_query["filter"] = filter_clauses
        
        return {"bool": bool_query}
    
    def _parse_results(self, response: dict) -> List[PaperSearchResult]:
        """解析搜索结果"""
        results = []
        
        for hit in response['hits']['hits']:
            source = hit['_source']
            
            # 提取作者名称列表
            authors = []
            for author in source.get('authors', []):
                authors.append(author.get('full_name', ''))
            
            # 提取机构名称列表
            affiliations = []
            for aff in source.get('affiliations', []):
                if aff.get('institution'):
                    affiliations.append(aff['institution'])
            
            # 提取高亮片段
            highlights = {}
            if 'highlight' in hit:
                for field, fragments in hit['highlight'].items():
                    highlights[field] = fragments
            
            result = PaperSearchResult(
                id=hit['_id'],
                title=source.get('title', ''),
                authors=authors,
                affiliations=affiliations,
                date=source.get('date'),
                abstract=source.get('abstract'),
                score=hit['_score'],
                highlights=highlights
            )
            results.append(result)
        
        return results
    
    def search_by_title(self, title: str, page: int = 1, page_size: int = 10) -> SearchResponse:
        """按标题搜索"""
        request = SearchRequest(
            query=title,
            fields=["title"],
            page=page,
            page_size=page_size
        )
        return self.search(request)
    
    def search_by_author(self, author: str, page: int = 1, page_size: int = 10) -> SearchResponse:
        """按作者搜索"""
        request = SearchRequest(
            query=author,
            fields=["authors.full_name"],
            page=page,
            page_size=page_size
        )
        return self.search(request)
    
    def search_by_affiliation(self, affiliation: str, page: int = 1, page_size: int = 10) -> SearchResponse:
        """按机构搜索"""
        request = SearchRequest(
            query=affiliation,
            fields=["affiliations.institution"],
            page=page,
            page_size=page_size
        )
        return self.search(request)
    
    def get_paper_by_id(self, paper_id: str) -> dict:
        """根据ID获取论文详情"""
        try:
            response = self.es.get(index=self.index_name, id=paper_id)
            return response['_source']
        except Exception as e:
            logger.error(f"获取论文详情失败: {str(e)}")
            return None
    
    def get_statistics(self) -> dict:
        """获取统计信息"""
        try:
            # 总文档数
            count_response = self.es.count(index=self.index_name)
            total_docs = count_response['count']
            
            # 年份分布
            year_agg = self.es.search(
                index=self.index_name,
                body={
                    "size": 0,
                    "aggs": {
                        "years": {
                            "terms": {
                                "field": "year",
                                "size": 20,
                                "order": {"_key": "desc"}
                            }
                        }
                    }
                }
            )
            
            year_distribution = {}
            for bucket in year_agg['aggregations']['years']['buckets']:
                year_distribution[bucket['key']] = bucket['doc_count']
            
            # 国家分布
            country_agg = self.es.search(
                index=self.index_name,
                body={
                    "size": 0,
                    "aggs": {
                        "countries": {
                            "nested": {
                                "path": "affiliations"
                            },
                            "aggs": {
                                "country_terms": {
                                    "terms": {
                                        "field": "affiliations.country",
                                        "size": 10
                                    }
                                }
                            }
                        }
                    }
                }
            )
            
            country_distribution = {}
            for bucket in country_agg['aggregations']['countries']['country_terms']['buckets']:
                country_distribution[bucket['key']] = bucket['doc_count']
            
            return {
                "total_documents": total_docs,
                "year_distribution": year_distribution,
                "country_distribution": country_distribution
            }
            
        except Exception as e:
            logger.error(f"获取统计信息失败: {str(e)}")
            return {}
