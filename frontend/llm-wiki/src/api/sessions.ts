import api from './client'
import type { PageData, SessionResponse, SessionCreate, SessionUpdate } from '../types'

export const sessionApi = {
  // 创建 Session
  create: (data: SessionCreate) => api.post('/sessions', data),
  
  // 获取 Session 列表
  list: (params?: { status?: string; page?: number; page_size?: number }) => 
    api.get('/sessions', { params }),
  
  // 获取 Session 详情
  get: (id: number) => api.get(`/sessions/${id}`),
  
  // 更新 Session
  update: (id: number, data: SessionUpdate) => api.put(`/sessions/${id}`, data),
  
  // 删除 Session
  delete: (id: number) => api.delete(`/sessions/${id}`),
  
  // 从 Session 创建文档
  createDocument: (id: number, title: string, content?: string) => 
    api.post(`/sessions/${id}/documents`, null, { params: { title, content } }),
}
