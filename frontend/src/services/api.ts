/**
 * API服务层
 */
import axios from 'axios'

const API_BASE_URL = '/api/v1'

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
})

// 搜索请求接口
export interface SearchRequest {
  query: string
  fields?: string[]
  page?: number
  page_size?: number
  year_from?: number
  year_to?: number
  author_filter?: string
}

// 搜索结果接口
export interface PaperSearchResult {
  id: string
  title: string
  authors: string[]
  affiliations: string[]
  date?: string
  abstract?: string
  score: number
  highlights: Record<string, string[]>
}

export interface SearchResponse {
  total: number
  page: number
  page_size: number
  results: PaperSearchResult[]
  took: number
}

// API方法
export const searchPapers = async (request: SearchRequest): Promise<SearchResponse> => {
  const response = await apiClient.post('/search', request)
  return response.data
}

export const searchByTitle = async (query: string, page = 1, pageSize = 10): Promise<SearchResponse> => {
  const response = await apiClient.get('/search/title', {
    params: { q: query, page, page_size: pageSize },
  })
  return response.data
}

export const searchByAuthor = async (query: string, page = 1, pageSize = 10): Promise<SearchResponse> => {
  const response = await apiClient.get('/search/author', {
    params: { q: query, page, page_size: pageSize },
  })
  return response.data
}

export const searchByAffiliation = async (query: string, page = 1, pageSize = 10): Promise<SearchResponse> => {
  const response = await apiClient.get('/search/affiliation', {
    params: { q: query, page, page_size: pageSize },
  })
  return response.data
}

export const getPaperById = async (id: string): Promise<any> => {
  const response = await apiClient.get(`/paper/${id}`)
  return response.data
}

export const getStatistics = async (): Promise<any> => {
  const response = await apiClient.get('/statistics')
  return response.data
}

export const checkHealth = async (): Promise<any> => {
  const response = await apiClient.get('/health')
  return response.data
}

export default apiClient
