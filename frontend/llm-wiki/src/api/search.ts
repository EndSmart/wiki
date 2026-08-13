import api from './client'

export const searchApi = {
  // 搜索
  search: (query: string, type?: string) => 
    api.get('/search', { params: { q: query, type } }),
}
