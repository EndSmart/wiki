import api from './client'
import type { TagResponse, TagCreate } from '../types'

export const tagApi = {
  // 创建标签
  create: (data: TagCreate) => api.post('/tags', data),
  
  // 获取标签列表
  list: () => api.get('/tags'),
  
  // 获取标签详情
  get: (id: number) => api.get(`/tags/${id}`),
  
  // 更新标签
  update: (id: number, data: TagCreate) => api.put(`/tags/${id}`, data),
  
  // 删除标签
  delete: (id: number) => api.delete(`/tags/${id}`),
  
  // 为文档添加标签
  addToDocument: (docId: number, tagId: number) => api.post(`/tags/documents/${docId}/tags/${tagId}`),
  
  // 移除文档标签
  removeFromDocument: (docId: number, tagId: number) => api.delete(`/tags/documents/${docId}/tags/${tagId}`),
}
