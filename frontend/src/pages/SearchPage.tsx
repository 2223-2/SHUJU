import React, { useState } from 'react'
import { Layout, Typography, Space, Statistic, Row, Col, Card, message, Button } from 'antd'
import { FileTextOutlined, ClockCircleOutlined, BarChartOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import SearchBox from '../components/SearchBox'
import SearchResults from '../components/SearchResults'
import { searchPapers, searchByTitle, searchByAuthor, searchByAffiliation } from '../services/api'
import type { SearchResponse } from '../services/api'

const { Header, Content, Footer } = Layout
const { Title } = Typography

const SearchPage: React.FC = () => {
  const navigate = useNavigate()
  const [loading, setLoading] = useState(false)
  const [searchResults, setSearchResults] = useState<SearchResponse | null>(null)

  const handleSearch = async (query: string, searchType: string, filters: any) => {
    if (!query.trim()) {
      message.warning('请输入搜索关键词')
      return
    }

    setLoading(true)
    try {
      let response: SearchResponse

      // 根据搜索类型调用不同的API
      switch (searchType) {
        case 'title':
          response = await searchByTitle(query, 1, 10)
          break
        case 'author':
          response = await searchByAuthor(query, 1, 10)
          break
        case 'affiliation':
          response = await searchByAffiliation(query, 1, 10)
          break
        default:
          // 全字段搜索
          response = await searchPapers({
            query,
            fields: ['title', 'authors', 'abstract', 'fulltext'],
            page: 1,
            page_size: 10,
            year_from: filters.yearFrom ? parseInt(filters.yearFrom) : undefined,
            year_to: filters.yearTo ? parseInt(filters.yearTo) : undefined,
            author_filter: filters.authorFilter || undefined,
          })
      }

      setSearchResults(response)

      if (response.total === 0) {
        message.info('未找到相关论文')
      }
    } catch (error: any) {
      message.error('搜索失败: ' + (error.message || '未知错误'))
      console.error('搜索错误:', error)
    } finally {
      setLoading(false)
    }
  }

  const handlePageChange = async (page: number, pageSize: number) => {
    // 实现分页逻辑（需要保存上次的搜索参数）
    message.info('分页功能开发中...')
  }

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ background: '#fff', padding: '0 50px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <Title level={3} style={{ margin: '16px 0', color: '#1890ff' }}>
            📚 学术论文检索系统
          </Title>
          <Button type="link" icon={<BarChartOutlined />} onClick={() => navigate('/statistics')}>
            统计分析
          </Button>
        </div>
      </Header>

      <Content style={{ padding: '24px 50px' }}>
        <div style={{ maxWidth: 1200, margin: '0 auto' }}>
          <div style={{ textAlign: 'center', marginBottom: 32 }}>
            <Title level={2}>发现学术世界的无限可能</Title>
            <Typography.Paragraph type="secondary">
              基于深度学习和现代信息检索技术的智能论文搜索引擎
            </Typography.Paragraph>
          </div>

          <SearchBox onSearch={handleSearch} loading={loading} />

          {searchResults && (
            <>
              <Row gutter={16} style={{ marginBottom: 24 }}>
                <Col span={8}>
                  <Card>
                    <Statistic
                      title="搜索结果"
                      value={searchResults.total}
                      suffix="篇"
                      prefix={<FileTextOutlined />}
                    />
                  </Card>
                </Col>
                <Col span={8}>
                  <Card>
                    <Statistic
                      title="查询耗时"
                      value={searchResults.took}
                      suffix="ms"
                      prefix={<ClockCircleOutlined />}
                      precision={2}
                    />
                  </Card>
                </Col>
                <Col span={8}>
                  <Card>
                    <Statistic
                      title="当前页"
                      value={searchResults.page}
                      suffix={`/ ${Math.ceil(searchResults.total / searchResults.page_size)}`}
                    />
                  </Card>
                </Col>
              </Row>

              <SearchResults
                results={searchResults.results}
                total={searchResults.total}
                page={searchResults.page}
                pageSize={searchResults.page_size}
                loading={loading}
                onPageChange={handlePageChange}
              />
            </>
          )}
        </div>
      </Content>

      <Footer style={{ textAlign: 'center', background: '#f0f2f5' }}>
        <Space direction="vertical">
          <Typography.Text type="secondary">
            学术论文检索系统 ©2024 | 基于 Grobid + Elasticsearch + FastAPI + React
          </Typography.Text>
          <Typography.Text type="secondary" style={{ fontSize: '12px' }}>
            采用现代信息检索技术 · BM25排序算法 · 深度学习文本解析
          </Typography.Text>
        </Space>
      </Footer>
    </Layout>
  )
}

export default SearchPage
