import api from './client'

export const ttsApi = {
  // 获取语音列表
  getVoices: () => api.get('/tts/voices'),
  
  // 文本转语音（流式）
  speak: (text: string, voice?: string, rate?: string) => {
    return api.post('/tts/speak', { text, voice, rate }, {
      responseType: 'blob',
    })
  },
  
  // 生成音频（返回 base64）
  generate: (text: string, voice?: string, rate?: string) => 
    api.post('/tts/generate', { text, voice, rate }),
}
