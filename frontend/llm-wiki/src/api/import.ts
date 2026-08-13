import api from './client'

export const importApi = {
  // 导入 HTML
  importHtml: (file: File, sessionTitle?: string) => {
    const formData = new FormData()
    formData.append('file', file)
    if (sessionTitle) formData.append('session_title', sessionTitle)
    return api.post('/import/html', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
  
  // 导入 Markdown
  importMarkdown: (file: File, sessionTitle?: string) => {
    const formData = new FormData()
    formData.append('file', file)
    if (sessionTitle) formData.append('session_title', sessionTitle)
    return api.post('/import/markdown', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
  
  // 导入文本
  importText: (content: string, sessionTitle?: string) => {
    const formData = new FormData()
    formData.append('content', content)
    if (sessionTitle) formData.append('session_title', sessionTitle)
    return api.post('/import/text', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
}
