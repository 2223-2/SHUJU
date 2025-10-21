import React, { useState } from 'react'
import { Input, Button, Select, Space, Form, Row, Col, Card } from 'antd'
import { SearchOutlined } from '@ant-design/icons'

const { Option } = Select

interface SearchBoxProps {
  onSearch: (query: string, searchType: string, filters: any) => void
  loading?: boolean
}

const SearchBox: React.FC<SearchBoxProps> = ({ onSearch, loading }) => {
  const [form] = Form.useForm()
  const [searchType, setSearchType] = useState('all')

  const handleSearch = () => {
    const values = form.getFieldsValue()
    onSearch(values.query || '', searchType, {
      yearFrom: values.yearFrom,
      yearTo: values.yearTo,
      authorFilter: values.authorFilter,
    })
  }

  return (
    <Card style={{ marginBottom: 24 }}>
      <Form form={form} layout="vertical" onFinish={handleSearch}>
        <Row gutter={16}>
          <Col xs={24} md={16}>
            <Form.Item name="query" style={{ marginBottom: 8 }}>
              <Input.Search
                size="large"
                placeholder="搜索论文标题、作者、摘要或全文..."
                enterButton={
                  <Button type="primary" icon={<SearchOutlined />} loading={loading}>
                    搜索
                  </Button>
                }
                onSearch={handleSearch}
              />
            </Form.Item>
          </Col>
          <Col xs={24} md={8}>
            <Form.Item label="搜索范围" style={{ marginBottom: 8 }}>
              <Select value={searchType} onChange={setSearchType} size="large">
                <Option value="all">全部字段</Option>
                <Option value="title">仅标题</Option>
                <Option value="author">仅作者</Option>
                <Option value="affiliation">仅机构</Option>
              </Select>
            </Form.Item>
          </Col>
        </Row>

        <Row gutter={16}>
          <Col xs={24} md={8}>
            <Form.Item name="yearFrom" label="起始年份">
              <Input placeholder="例如: 2020" type="number" />
            </Form.Item>
          </Col>
          <Col xs={24} md={8}>
            <Form.Item name="yearTo" label="结束年份">
              <Input placeholder="例如: 2023" type="number" />
            </Form.Item>
          </Col>
          <Col xs={24} md={8}>
            <Form.Item name="authorFilter" label="作者过滤">
              <Input placeholder="按作者名过滤" />
            </Form.Item>
          </Col>
        </Row>
      </Form>
    </Card>
  )
}

export default SearchBox
