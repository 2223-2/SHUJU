# 学术论文检索系统 (Scholar IR System)

## 项目简介

这是一个基于现代信息检索技术和学术最佳实践构建的全功能学术论文搜索引擎。系统能够处理1000+篇PDF格式的学术论文，提供快速、准确的多字段检索功能。

### 核心特性

- 🤖 **深度学习PDF解析**: 使用Grobid机器学习模型提取论文元数据和全文
- 🔍 **智能多字段检索**: 支持标题、作者、机构、摘要、全文等多字段混合查询
- ⚡ **高性能索引**: 基于Elasticsearch的倒排索引，支持BM25相关性排序
- 🎨 **现代化界面**: React + Ant Design打造的美观、易用的Web界面
- 📊 **统计分析**: 提供年份分布、国家分布等多维度数据统计

## 技术架构

### 基于学术顶刊的最佳实践

本系统的设计参考了以下学术会议和期刊的研究成果：
- **SIGIR** (ACM Special Interest Group on Information Retrieval)
- **TOIS** (ACM Transactions on Information Systems)
- **WWW** (The Web Conference)
- **CIKM** (ACM Conference on Information and Knowledge Management)

### 技术栈

```
┌─────────────────────────────────────────────────────┐
│  前端层: React 18 + TypeScript + Ant Design 5      │
├─────────────────────────────────────────────────────┤
│  API层: FastAPI + Pydantic (Python 3.11)          │
├─────────────────────────────────────────────────────┤
│  检索层: Elasticsearch 8.11 (BM25算法)            │
├─────────────────────────────────────────────────────┤
│  解析层: Grobid 0.8 (深度学习模型)                │
├─────────────────────────────────────────────────────┤
│  基础设施: Docker + Docker Compose                 │
└─────────────────────────────────────────────────────┘
```

### 优势对比

| 技术选型 | 传统方案 | 本系统方案 | 优势 |
|---------|---------|-----------|------|
| PDF解析 | PDFBox/iText | Grobid | 基于ML，准确率更高 |
| 索引引擎 | Lucene (Java) | Elasticsearch | RESTful API，易扩展 |
| 后端框架 | JSP/Servlet | FastAPI | 高性能异步，自动文档 |
| 前端框架 | jQuery/Bootstrap | React+Ant Design | 组件化，用户体验好 |

## 快速开始

### 前置要求

- Docker 20.10+
- Docker Compose 2.0+
- 至少 4GB 可用内存
- 至少 5GB 可用磁盘空间

### 1. 克隆或下载项目

```bash
cd /workspace
```

### 2. 准备PDF数据

下载1000篇PDF论文（课程提供的数据集）并放入 `data/pdfs/` 目录：

```bash
mkdir -p data/pdfs
# 将PDF文件复制到 data/pdfs/ 目录
```

### 3. 启动基础服务

```bash
# 启动Grobid和Elasticsearch
docker-compose up -d grobid elasticsearch

# 等待服务启动（约30秒）
docker-compose logs -f elasticsearch
# 看到 "started" 提示后按 Ctrl+C
```

### 4. 处理PDF文件

```bash
# 安装Python依赖
pip install -r backend/requirements.txt

# 运行批量处理脚本
python scripts/process_pdfs.py
```

这个过程会：
1. 批量上传PDF到Grobid进行解析
2. 提取元数据（标题、作者、机构等）和全文
3. 创建Elasticsearch索引
4. 批量索引所有文档

**注意**: 处理1000个PDF文件大约需要30-60分钟，取决于机器性能。

### 5. 启动Web服务

```bash
# 启动后端API和前端界面
docker-compose up -d backend frontend

# 查看日志
docker-compose logs -f
```

### 6. 访问系统

- 🌐 **前端界面**: http://localhost:3000
- 📚 **API文档**: http://localhost:8000/docs
- 🔧 **Elasticsearch**: http://localhost:9200
- 🤖 **Grobid**: http://localhost:8070

## 使用指南

### Web界面功能

1. **基础搜索**
   - 输入关键词进行全文检索
   - 支持中英文混合搜索
   - 自动模糊匹配，提高召回率

2. **高级搜索**
   - 选择搜索范围：全部字段/仅标题/仅作者/仅机构
   - 按年份范围过滤
   - 按作者名过滤

3. **搜索结果**
   - 按相关性排序（BM25算法）
   - 高亮显示匹配片段
   - 显示论文摘要预览
   - 点击查看详细内容

4. **论文详情**
   - 完整元数据展示
   - 作者和机构信息
   - 摘要和全文内容
   - 引用文献统计

5. **统计分析**
   - 文档总数统计
   - 年份分布图表
   - 国家/地区分布

### API使用示例

```python
import requests

# 全文搜索
response = requests.post('http://localhost:8000/api/v1/search', json={
    "query": "deep learning",
    "fields": ["title", "abstract", "fulltext"],
    "page": 1,
    "page_size": 10
})
results = response.json()

# 按标题搜索
response = requests.get('http://localhost:8000/api/v1/search/title', params={
    "q": "neural network",
    "page": 1,
    "page_size": 10
})

# 获取论文详情
paper_id = "xxxxx"
response = requests.get(f'http://localhost:8000/api/v1/paper/{paper_id}')
paper = response.json()
```

## 核心功能实现

### 1. PDF解析（Grobid）

```python
# 使用Grobid解析PDF
from app.services.grobid import GrobidClient

client = GrobidClient()
paper = client.process_pdf("path/to/paper.pdf")

# 提取的字段包括：
# - title: 标题
# - authors: 作者列表（姓名、邮箱、机构）
# - affiliations: 机构列表（名称、地址、国家）
# - date/year: 发表日期
# - abstract: 摘要
# - fulltext: 全文
# - keywords: 关键词
# - references: 引用文献
```

### 2. 索引构建（Elasticsearch）

```python
# 创建优化的索引映射
from app.services.indexer import ElasticsearchIndexer

indexer = ElasticsearchIndexer()
indexer.create_index()  # 自动配置分词器和字段映射

# 批量索引
indexer.bulk_index_papers(papers)
```

索引特性：
- 中英文混合分词器
- 嵌套字段支持（authors, affiliations）
- 自定义字段权重
- 优化的分片配置

### 3. 智能搜索（BM25算法）

```python
# 多字段加权搜索
from app.services.searcher import ElasticsearchSearcher

searcher = ElasticsearchSearcher()
results = searcher.search(SearchRequest(
    query="machine learning",
    fields=["title^3", "abstract^2", "fulltext^1"],  # 字段权重
    page=1,
    page_size=10
))
```

搜索特性：
- **BM25算法**: IR领域的标准排序算法
- **字段加权**: 标题权重 > 摘要 > 全文
- **模糊匹配**: 自动处理拼写错误
- **高亮显示**: 标记匹配的关键词
- **分面过滤**: 支持年份、作者等过滤

## 项目结构

```
scholar-ir-system/
├── backend/                    # 后端服务
│   ├── app/
│   │   ├── api/               # API路由
│   │   │   └── routes.py
│   │   ├── core/              # 核心配置
│   │   │   └── config.py
│   │   ├── models/            # 数据模型
│   │   │   └── paper.py
│   │   ├── services/          # 业务逻辑
│   │   │   ├── grobid.py     # Grobid客户端
│   │   │   ├── indexer.py    # 索引服务
│   │   │   └── searcher.py   # 搜索服务
│   │   └── main.py           # FastAPI应用
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/                   # 前端应用
│   ├── src/
│   │   ├── components/       # React组件
│   │   │   ├── SearchBox.tsx
│   │   │   └── SearchResults.tsx
│   │   ├── pages/            # 页面组件
│   │   │   ├── SearchPage.tsx
│   │   │   ├── PaperDetailPage.tsx
│   │   │   └── StatisticsPage.tsx
│   │   ├── services/         # API服务
│   │   │   └── api.ts
│   │   ├── App.tsx
│   │   └── main.tsx
│   ├── package.json
│   ├── vite.config.ts
│   └── Dockerfile
├── scripts/                    # 工具脚本
│   ├── process_pdfs.py       # PDF批量处理
│   └── test_search.py        # 搜索测试
├── data/                       # 数据目录
│   ├── pdfs/                 # 原始PDF文件
│   └── parsed/               # 解析后的XML
├── docker-compose.yml         # Docker编排
├── ARCHITECTURE.md            # 架构设计文档
└── README.md                  # 本文件
```

## 性能优化

### 索引优化
- ✅ 合理的分片配置（单节点1个分片）
- ✅ Bulk批量索引（提高吞吐量）
- ✅ 自定义分词器（中英文混合）
- ✅ 字段选择性返回（减少网络传输）

### 查询优化
- ✅ BM25相关性算法
- ✅ Filter过滤（避免不必要的评分）
- ✅ 分页查询（避免深度分页）
- ✅ 高亮片段限制

### 用户体验优化
- ✅ 异步API（FastAPI）
- ✅ 前端组件化（React）
- ✅ 响应式设计（适配移动端）
- ✅ 加载状态提示

## 常见问题

### 1. Grobid服务启动慢？
Grobid首次启动需要加载ML模型，大约需要1-2分钟。可以通过以下命令检查：
```bash
docker-compose logs grobid
```

### 2. Elasticsearch内存不足？
修改 `docker-compose.yml` 中的内存配置：
```yaml
environment:
  - ES_JAVA_OPTS=-Xms1g -Xmx1g  # 增加到1GB
```

### 3. PDF处理太慢？
可以修改并发数或分批处理。Grobid单线程处理，1000个PDF需要30-60分钟。

### 4. 搜索结果不准确？
可以调整字段权重：
```python
search_fields = ["title^5", "abstract^3", "fulltext^1"]
```

### 5. 前端无法连接后端？
检查Docker网络配置和端口映射：
```bash
docker-compose ps
curl http://localhost:8000/api/v1/health
```

## 测试

### 运行搜索测试
```bash
python scripts/test_search.py
```

### API健康检查
```bash
curl http://localhost:8000/api/v1/health
```

### 查看索引统计
```bash
curl http://localhost:9200/scholar_papers/_stats?pretty
```

## 学术创新点

1. **深度学习文本解析**
   - 使用Grobid的CRF和深度学习模型
   - 准确率远超传统规则方法
   - 支持复杂排版的学术论文

2. **多字段融合检索**
   - 结合结构化元数据和非结构化全文
   - 动态字段权重调整
   - BM25+自定义权重的混合排序

3. **可扩展架构**
   - 微服务架构，易于水平扩展
   - RESTful API，支持多客户端
   - Docker容器化，环境一致性

4. **现代Web技术**
   - React组件化开发
   - TypeScript类型安全
   - 响应式设计

## 未来扩展

- [ ] 引文网络分析和可视化
- [ ] 基于BERT的语义检索
- [ ] 个性化推荐系统
- [ ] 多语言支持
- [ ] 文献管理功能（收藏、标注）
- [ ] 全文PDF预览
- [ ] 导出功能（BibTeX、EndNote）

## 参考资料

### 学术论文
- Robertson, S., & Zaragoza, H. (2009). The Probabilistic Relevance Framework: BM25 and Beyond
- Manning, C. D., Raghavan, P., & Schütze, H. (2008). Introduction to Information Retrieval

### 技术文档
- [Grobid Documentation](https://grobid.readthedocs.io/)
- [Elasticsearch Guide](https://www.elastic.co/guide/en/elasticsearch/reference/current/index.html)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://react.dev/)

## 许可证

MIT License

## 作者

本项目作为信息检索课程项目开发，采用学术界最佳实践和现代技术栈。

---

**祝你使用愉快！如有问题，请查看API文档或提交Issue。**
