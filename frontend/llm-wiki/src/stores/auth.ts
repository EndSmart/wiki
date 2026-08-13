import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '../api/auth'
import type { UserResponse, UserCreate } from '../types'

export interface LoginCredentials {
  username: string
  password: string
}

export const useAuthStore = defineStore('auth', () => {
  // State
  const user = ref<UserResponse | null>(null)
  const token = ref<string | null>(localStorage.getItem('token'))
  const loading = ref(false)

  // Getters
  const isLoggedIn = computed(() => !!token.value && !!user.value)

  // Actions
  function setAuth(authData: { access_token: string; user: UserResponse }) {
    token.value = authData.access_token
    user.value = authData.user
    localStorage.setItem('token', authData.access_token)
    localStorage.setItem('user', JSON.stringify(authData.user))
  }

  function clearAuth() {
    token.value = null
    user.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('user')
  }

  async function login(credentials: LoginCredentials) {
    loading.value = true
    try {
      const res = await authApi.login(credentials) as any
      if (res.code === 200 || res.access_token) {
        // 后端直接返回 Token 结构
        const authData = res.data || res
        setAuth(authData)
        return true
      }
      return false
    } finally {
      loading.value = false
    }
  }

  async function register(data: UserCreate) {
    loading.value = true
    try {
      const res = await authApi.register(data) as any
      return res.code === 200
    } finally {
      loading.value = false
    }
  }

  async function fetchCurrentUser() {
    if (!token.value) return null
    try {
      const res = await authApi.me() as any
      if (res.code === 200) {
        user.value = res.data
        localStorage.setItem('user', JSON.stringify(res.data))
        return res.data
      }
    } catch (e) {
      clearAuth()
    }
    return null
  }

  function logout() {
    clearAuth()
  }

  function init() {
    const savedUser = localStorage.getItem('user')
    if (savedUser) {
      try {
        user.value = JSON.parse(savedUser)
      } catch {
        clearAuth()
      }
    }
  }

  return {
    user,
    token,
    loading,
    isLoggedIn,
    login,
    register,
    fetchCurrentUser,
    logout,
    init,
  }
})
