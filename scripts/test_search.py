#!/usr/bin/env python3
"""
搜索功能测试脚本
"""
import sys
from pathlib import Path

# 添加父目录到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent / 'backend'))

from app.services.searcher import ElasticsearchSearcher
from app.models.paper import SearchRequest


def main():
    """测试搜索功能"""
    print("=" * 60)
    print("搜索功能测试")
    print("=" * 60)
    
    searcher = ElasticsearchSearcher()
    
    # 测试1: 全文搜索
    print("\n测试1: 搜索 'computer' ...")
    request = SearchRequest(
        query="computer",
        fields=["title", "abstract", "fulltext"],
        page=1,
        page_size=5
    )
    response = searcher.search(request)
    print(f"找到 {response.total} 篇论文，耗时 {response.took:.2f}ms")
    for i, result in enumerate(response.results, 1):
        print(f"\n{i}. {result.title}")
        print(f"   作者: {', '.join(result.authors[:3])}")
        print(f"   分数: {result.score:.2f}")
    
    # 测试2: 按标题搜索
    print("\n" + "=" * 60)
    print("测试2: 按标题搜索 'machine learning' ...")
    response = searcher.search_by_title("machine learning", page_size=3)
    print(f"找到 {response.total} 篇论文")
    for i, result in enumerate(response.results, 1):
        print(f"\n{i}. {result.title}")
    
    # 测试3: 统计信息
    print("\n" + "=" * 60)
    print("测试3: 获取统计信息...")
    stats = searcher.get_statistics()
    print(f"总文档数: {stats.get('total_documents', 0)}")
    print(f"年份分布: {stats.get('year_distribution', {})}")
    print(f"国家分布: {stats.get('country_distribution', {})}")
    
    print("\n" + "=" * 60)
    print("测试完成！")
    print("=" * 60)


if __name__ == "__main__":
    main()
