# 快速启动指南

## 🚀 5分钟快速上手

### 步骤1：检查环境

确保已安装Docker和Docker Compose：

```bash
docker --version
docker-compose --version
```

### 步骤2：准备PDF数据

```bash
# 创建数据目录
mkdir -p data/pdfs

# 下载课程提供的1000篇PDF文件（提取码：1234）
# 下载链接：https://pan.baidu.com/s/... 
# 将下载的PDF文件解压到 data/pdfs/ 目录
```

### 步骤3：启动基础服务

```bash
# 启动Grobid和Elasticsearch
docker-compose up -d grobid elasticsearch

# 查看服务状态（等待约30秒）
docker-compose ps
```

### 步骤4：处理PDF文件

```bash
# 安装Python依赖
cd backend
pip install -r requirements.txt
cd ..

# 运行批量处理脚本
python scripts/process_pdfs.py
```

⏱️ **预计耗时**: 1000个PDF约需30-60分钟

### 步骤5：启动Web服务

```bash
# 启动后端和前端
docker-compose up -d backend frontend

# 查看日志
docker-compose logs -f backend
```

### 步骤6：访问系统

打开浏览器访问：

- 🌐 **Web界面**: http://localhost:3000
- 📚 **API文档**: http://localhost:8000/docs

## 📋 常用命令

### 查看服务状态
```bash
docker-compose ps
```

### 查看日志
```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f backend
docker-compose logs -f elasticsearch
```

### 重启服务
```bash
# 重启所有服务
docker-compose restart

# 重启特定服务
docker-compose restart backend
```

### 停止服务
```bash
# 停止所有服务
docker-compose down

# 停止并删除数据卷
docker-compose down -v
```

### 重建索引
```bash
# 删除并重建索引
curl -X POST http://localhost:8000/api/v1/admin/rebuild-index
```

## 🧪 测试功能

### 1. 健康检查
```bash
curl http://localhost:8000/api/v1/health
```

### 2. 搜索测试
```bash
python scripts/test_search.py
```

### 3. API测试
```bash
# 搜索"machine learning"
curl -X POST http://localhost:8000/api/v1/search \
  -H "Content-Type: application/json" \
  -d '{"query": "machine learning", "page": 1, "page_size": 5}'
```

## ⚠️ 故障排除

### Grobid启动失败
```bash
# 检查日志
docker-compose logs grobid

# 重启服务
docker-compose restart grobid
```

### Elasticsearch内存不足
编辑 `docker-compose.yml`，增加内存：
```yaml
environment:
  - ES_JAVA_OPTS=-Xms1g -Xmx1g
```

### 前端无法连接后端
```bash
# 检查后端是否运行
curl http://localhost:8000/api/v1/

# 检查Docker网络
docker network inspect scholar-ir-system_scholar-network
```

### PDF处理卡住
```bash
# 检查Grobid服务
curl http://localhost:8070/api/version

# 查看处理脚本日志
python scripts/process_pdfs.py 2>&1 | tee process.log
```

## 📊 验证安装

访问 http://localhost:3000，你应该看到：

1. ✅ 搜索框界面
2. ✅ 输入关键词进行搜索
3. ✅ 查看搜索结果
4. ✅ 点击查看论文详情
5. ✅ 访问统计分析页面

## 🎯 下一步

- 阅读 [README.md](README.md) 了解详细功能
- 查看 [ARCHITECTURE.md](ARCHITECTURE.md) 了解系统设计
- 访问 http://localhost:8000/docs 查看API文档

---

**遇到问题？** 请检查上述故障排除章节或查看完整文档。
