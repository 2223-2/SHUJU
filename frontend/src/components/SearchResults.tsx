import React from 'react'
import { List, Card, Tag, Typography, Space, Divider } from 'antd'
import { UserOutlined, BankOutlined, CalendarOutlined, FileTextOutlined } from '@ant-design/icons'
import { useNavigate } from 'react-router-dom'
import type { PaperSearchResult } from '../services/api'

const { Title, Paragraph, Text } = Typography

interface SearchResultsProps {
  results: PaperSearchResult[]
  total: number
  page: number
  pageSize: number
  loading: boolean
  onPageChange: (page: number, pageSize: number) => void
}

const SearchResults: React.FC<SearchResultsProps> = ({
  results,
  total,
  page,
  pageSize,
  loading,
  onPageChange,
}) => {
  const navigate = useNavigate()

  const renderHighlight = (text: string | undefined, highlights: string[] | undefined) => {
    if (highlights && highlights.length > 0) {
      return <div dangerouslySetInnerHTML={{ __html: highlights[0] }} />
    }
    return text
  }

  return (
    <List
      loading={loading}
      itemLayout="vertical"
      size="large"
      pagination={{
        current: page,
        pageSize: pageSize,
        total: total,
        onChange: onPageChange,
        showSizeChanger: true,
        showTotal: (total) => `共 ${total} 篇论文`,
        pageSizeOptions: ['10', '20', '50'],
      }}
      dataSource={results}
      renderItem={(item) => (
        <Card
          hoverable
          style={{ marginBottom: 16 }}
          onClick={() => navigate(`/paper/${item.id}`)}
        >
          <Space direction="vertical" size="small" style={{ width: '100%' }}>
            <Title level={4} style={{ marginBottom: 8 }}>
              {renderHighlight(item.title, item.highlights.title)}
            </Title>

            <Space wrap>
              {item.authors.slice(0, 5).map((author, idx) => (
                <Tag key={idx} icon={<UserOutlined />} color="blue">
                  {author}
                </Tag>
              ))}
              {item.authors.length > 5 && <Tag>+{item.authors.length - 5} 更多</Tag>}
            </Space>

            {item.affiliations.length > 0 && (
              <Space wrap>
                {item.affiliations.slice(0, 3).map((aff, idx) => (
                  <Tag key={idx} icon={<BankOutlined />} color="green">
                    {aff}
                  </Tag>
                ))}
              </Space>
            )}

            {item.date && (
              <Text type="secondary">
                <CalendarOutlined /> {item.date}
              </Text>
            )}

            {item.abstract && (
              <Paragraph
                ellipsis={{ rows: 3, expandable: false }}
                style={{ marginTop: 8, marginBottom: 0 }}
              >
                {renderHighlight(item.abstract, item.highlights.abstract)}
              </Paragraph>
            )}

            {item.highlights.fulltext && (
              <div>
                <Divider style={{ margin: '8px 0' }} />
                <Text type="secondary">
                  <FileTextOutlined /> 全文片段：
                </Text>
                <Paragraph
                  style={{ marginTop: 4, marginBottom: 0, fontSize: '13px' }}
                  ellipsis={{ rows: 2 }}
                >
                  <div
                    dangerouslySetInnerHTML={{
                      __html: item.highlights.fulltext.join(' ... '),
                    }}
                  />
                </Paragraph>
              </div>
            )}

            <Text type="secondary" style={{ fontSize: '12px' }}>
              相关度分数: {item.score.toFixed(2)}
            </Text>
          </Space>
        </Card>
      )}
    />
  )
}

export default SearchResults
