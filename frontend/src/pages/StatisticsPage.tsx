import React, { useEffect, useState } from 'react'
import { Layout, Card, Typography, Row, Col, Statistic, Spin, message, Button, Table } from 'antd'
import { ArrowLeftOutlined, FileTextOutlined, DatabaseOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import { getStatistics } from '../services/api'

const { Header, Content } = Layout
const { Title } = Typography

const StatisticsPage: React.FC = () => {
  const navigate = useNavigate()
  const [loading, setLoading] = useState(true)
  const [stats, setStats] = useState<any>(null)

  useEffect(() => {
    loadStatistics()
  }, [])

  const loadStatistics = async () => {
    setLoading(true)
    try {
      const data = await getStatistics()
      setStats(data)
    } catch (error: any) {
      message.error('加载统计信息失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <Layout style={{ minHeight: '100vh' }}>
        <Content style={{ display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
          <Spin size="large" tip="加载统计数据..." />
        </Content>
      </Layout>
    )
  }

  const yearData = stats?.year_distribution
    ? Object.entries(stats.year_distribution)
        .map(([year, count]: any) => ({ year, count }))
        .sort((a, b) => b.year - a.year)
    : []

  const countryData = stats?.country_distribution
    ? Object.entries(stats.country_distribution)
        .map(([country, count]: any) => ({ country, count }))
        .sort((a: any, b: any) => b.count - a.count)
    : []

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ background: '#fff', padding: '0 50px' }}>
        <Button type="text" icon={<ArrowLeftOutlined />} onClick={() => navigate('/')}>
          返回搜索
        </Button>
      </Header>

      <Content style={{ padding: '24px 50px' }}>
        <div style={{ maxWidth: 1200, margin: '0 auto' }}>
          <Title level={2} style={{ marginBottom: 24 }}>
            📊 数据统计分析
          </Title>

          <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
            <Col xs={24} md={8}>
              <Card>
                <Statistic
                  title="总文档数"
                  value={stats?.total_documents || 0}
                  prefix={<FileTextOutlined />}
                  suffix="篇"
                />
              </Card>
            </Col>
            <Col xs={24} md={8}>
              <Card>
                <Statistic
                  title="索引大小"
                  value={
                    stats?.index_info?.size_in_bytes
                      ? (stats.index_info.size_in_bytes / 1024 / 1024).toFixed(2)
                      : 0
                  }
                  prefix={<DatabaseOutlined />}
                  suffix="MB"
                />
              </Card>
            </Col>
            <Col xs={24} md={8}>
              <Card>
                <Statistic
                  title="索引状态"
                  value={stats?.index_info?.status || 'Unknown'}
                  valueStyle={{ color: stats?.index_info?.status === 'healthy' ? '#3f8600' : '#cf1322' }}
                />
              </Card>
            </Col>
          </Row>

          <Row gutter={[16, 16]}>
            <Col xs={24} md={12}>
              <Card title="年份分布" style={{ height: '100%' }}>
                <Table
                  dataSource={yearData}
                  columns={[
                    { title: '年份', dataIndex: 'year', key: 'year' },
                    { title: '论文数量', dataIndex: 'count', key: 'count' },
                  ]}
                  pagination={false}
                  size="small"
                  scroll={{ y: 300 }}
                />
              </Card>
            </Col>
            <Col xs={24} md={12}>
              <Card title="国家/地区分布" style={{ height: '100%' }}>
                <Table
                  dataSource={countryData}
                  columns={[
                    { title: '国家/地区', dataIndex: 'country', key: 'country' },
                    { title: '论文数量', dataIndex: 'count', key: 'count' },
                  ]}
                  pagination={false}
                  size="small"
                  scroll={{ y: 300 }}
                />
              </Card>
            </Col>
          </Row>
        </div>
      </Content>
    </Layout>
  )
}

export default StatisticsPage
