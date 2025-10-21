import React, { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Layout, Card, Typography, Space, Tag, Divider, Button, Spin, message, Descriptions } from 'antd'
import { ArrowLeftOutlined, UserOutlined, BankOutlined, CalendarOutlined, FileTextOutlined } from '@ant-design/icons'
import { getPaperById } from '../services/api'

const { Header, Content } = Layout
const { Title, Paragraph, Text } = Typography

const PaperDetailPage: React.FC = () => {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [paper, setPaper] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (id) {
      loadPaperDetail(id)
    }
  }, [id])

  const loadPaperDetail = async (paperId: string) => {
    setLoading(true)
    try {
      const data = await getPaperById(paperId)
      setPaper(data)
    } catch (error: any) {
      message.error('加载论文详情失败: ' + (error.message || '未知错误'))
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <Layout style={{ minHeight: '100vh' }}>
        <Content style={{ display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
          <Spin size="large" tip="加载中..." />
        </Content>
      </Layout>
    )
  }

  if (!paper) {
    return (
      <Layout style={{ minHeight: '100vh' }}>
        <Content style={{ padding: '50px', textAlign: 'center' }}>
          <Title level={3}>论文未找到</Title>
          <Button type="primary" onClick={() => navigate('/')}>
            返回首页
          </Button>
        </Content>
      </Layout>
    )
  }

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ background: '#fff', padding: '0 50px' }}>
        <Button type="text" icon={<ArrowLeftOutlined />} onClick={() => navigate('/')}>
          返回搜索
        </Button>
      </Header>

      <Content style={{ padding: '24px 50px' }}>
        <div style={{ maxWidth: 1000, margin: '0 auto' }}>
          <Card>
            <Space direction="vertical" size="large" style={{ width: '100%' }}>
              <div>
                <Title level={2}>{paper.title}</Title>
              </div>

              <Descriptions column={1} bordered>
                <Descriptions.Item label={<><UserOutlined /> 作者</>}>
                  <Space wrap>
                    {paper.authors?.map((author: any, idx: number) => (
                      <Tag key={idx} color="blue">
                        {author.full_name}
                        {author.email && ` (${author.email})`}
                      </Tag>
                    ))}
                  </Space>
                </Descriptions.Item>

                {paper.affiliations && paper.affiliations.length > 0 && (
                  <Descriptions.Item label={<><BankOutlined /> 机构</>}>
                    <Space direction="vertical">
                      {paper.affiliations.map((aff: any, idx: number) => (
                        <div key={idx}>
                          <Tag color="green">{aff.institution}</Tag>
                          {aff.department && <Text type="secondary"> {aff.department}</Text>}
                          {aff.address && <Text type="secondary"> · {aff.address}</Text>}
                          {aff.country && <Text type="secondary"> · {aff.country}</Text>}
                        </div>
                      ))}
                    </Space>
                  </Descriptions.Item>
                )}

                {paper.date && (
                  <Descriptions.Item label={<><CalendarOutlined /> 发表日期</>}>
                    {paper.date} {paper.year && `(${paper.year})`}
                  </Descriptions.Item>
                )}

                {paper.keywords && paper.keywords.length > 0 && (
                  <Descriptions.Item label="关键词">
                    <Space wrap>
                      {paper.keywords.map((keyword: string, idx: number) => (
                        <Tag key={idx}>{keyword}</Tag>
                      ))}
                    </Space>
                  </Descriptions.Item>
                )}

                {paper.references_count !== undefined && (
                  <Descriptions.Item label="引用文献">
                    {paper.references_count} 篇
                  </Descriptions.Item>
                )}
              </Descriptions>

              {paper.abstract && (
                <div>
                  <Divider orientation="left">
                    <Text strong>摘要</Text>
                  </Divider>
                  <Paragraph style={{ fontSize: '15px', lineHeight: '1.8' }}>
                    {paper.abstract}
                  </Paragraph>
                </div>
              )}

              {paper.fulltext && (
                <div>
                  <Divider orientation="left">
                    <Text strong><FileTextOutlined /> 全文内容</Text>
                  </Divider>
                  <Paragraph
                    style={{
                      fontSize: '14px',
                      lineHeight: '1.8',
                      textAlign: 'justify',
                      whiteSpace: 'pre-wrap',
                    }}
                  >
                    {paper.fulltext}
                  </Paragraph>
                </div>
              )}
            </Space>
          </Card>
        </div>
      </Content>
    </Layout>
  )
}

export default PaperDetailPage
