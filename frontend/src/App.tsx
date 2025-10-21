import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { ConfigProvider } from 'antd'
import zhCN from 'antd/locale/zh_CN'
import SearchPage from './pages/SearchPage'
import PaperDetailPage from './pages/PaperDetailPage'
import StatisticsPage from './pages/StatisticsPage'

function App() {
  return (
    <ConfigProvider locale={zhCN}>
      <Router>
        <Routes>
          <Route path="/" element={<SearchPage />} />
          <Route path="/paper/:id" element={<PaperDetailPage />} />
          <Route path="/statistics" element={<StatisticsPage />} />
        </Routes>
      </Router>
    </ConfigProvider>
  )
}

export default App
