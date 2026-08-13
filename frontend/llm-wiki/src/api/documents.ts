import api from './client'
import type { PageData, DocumentResponse, DocumentCreate, DocumentUpdate, DocumentAssemble, BlockCreate } from '../types'

export const documentApi = {
  // 创建文档
  create: (data: DocumentCreate) => api.post('/documents', data),
  
  // 获取文档列表
  list: (params?: { session_id?: number; status?: string; parent_id?: number; page?: number; page_size?: number }) => 
    api.get('/documents', { params }),
  
  // 获取文档详情
  get: (id: number) => api.get(`/documents/${id}`),
  
  // 更新文档
  update: (id: number, data: DocumentUpdate) => api.put(`/documents/${id}`, data),
  
  // 删除文档
  delete: (id: number) => api.delete(`/documents/${id}`),
  
  // 组装文档
  assemble: (id: number, data: DocumentAssemble) => api.post(`/documents/${id}/assemble`, data),
  
  // 导出文档
  export: (id: number, format: string = 'markdown') => {
    if (format === 'pdf') {
      return api.get(`/documents/${id}/export`, { 
        params: { format },
        responseType: 'blob',
      })
    }
    return api.get(`/documents/${id}/export`, { params: { format } })
  },
  
  // 添加 block
  addBlock: (id: number, data: BlockCreate) => api.post(`/documents/${id}/blocks`, data),
}
