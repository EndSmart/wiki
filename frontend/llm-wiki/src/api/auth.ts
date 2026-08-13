import api from './client'
import type { UserCreate, UserResponse } from '../types'

export interface LoginCredentials {
  username: string
  password: string
}

export interface AuthResponse {
  access_token: string
  token_type: string
  user: UserResponse
}

export const authApi = {
  // 注册
  register: (data: UserCreate) => api.post('/auth/register', data) as Promise<{ code: number; data: UserResponse }>,
  
  // 登录
  login: (data: LoginCredentials) => {
    const formData = new URLSearchParams()
    formData.append('username', data.username)
    formData.append('password', data.password)
    return api.post('/auth/login', formData, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    }) as Promise<{ code: number; data: AuthResponse }>
  },
  
  // 获取当前用户
  me: () => api.get('/auth/me') as Promise<{ code: number; data: UserResponse }>,
}
