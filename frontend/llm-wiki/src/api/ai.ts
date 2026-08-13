import api from './client'

export interface AISummaryResponse {
  code: number
  data: {
    document_id: number
    title: string
    summary: string
    keywords: string[]
    key_points: string[]
    source: string
  }
}

export interface AIStatusResponse {
  code: number
  data: {
    available: boolean
    model: string | null
    source: string
  }
}

export const aiApi = {
  // 获取 AI 服务状态
  status: () => api.get('/ai/status') as Promise<AIStatusResponse>,
  
  // 生成文档摘要
  summarize: (docId: number) => api.post(`/ai/summarize/${docId}`) as Promise<AISummaryResponse>,
  
  // 建议标题
  suggestTitle: (content: string) => api.post('/ai/suggest-title', null, { params: { content } }) as Promise<{ code: number; data: { title: string } }>,
}
