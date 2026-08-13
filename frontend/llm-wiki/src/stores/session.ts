import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { sessionApi } from '../api/sessions'
import type { SessionResponse, SessionCreate } from '../types'

export const useSessionStore = defineStore('session', () => {
  // State
  const sessions = ref<SessionResponse[]>([])
  const currentSession = ref<SessionResponse | null>(null)
  const loading = ref(false)
  const total = ref(0)

  // Getters
  const activeSessions = computed(() => 
    sessions.value.filter(s => s.status === 'active')
  )

  // Actions
  async function fetchSessions(params?: { status?: string; page?: number; page_size?: number }) {
    loading.value = true
    try {
      const res = await sessionApi.list(params) as any
      if (res.code === 200) {
        sessions.value = res.data.items
        total.value = res.data.total
      }
    } finally {
      loading.value = false
    }
  }

  async function createSession(data: SessionCreate) {
    const res = await sessionApi.create(data) as any
    if (res.code === 200) {
      sessions.value.unshift(res.data)
      return res.data
    }
    return null
  }

  async function fetchSession(id: number) {
    const res = await sessionApi.get(id) as any
    if (res.code === 200) {
      currentSession.value = res.data
      return res.data
    }
    return null
  }

  async function deleteSession(id: number) {
    const res = await sessionApi.delete(id) as any
    if (res.code === 200) {
      sessions.value = sessions.value.filter(s => s.id !== id)
    }
    return res
  }

  return {
    sessions,
    currentSession,
    loading,
    total,
    activeSessions,
    fetchSessions,
    createSession,
    fetchSession,
    deleteSession,
  }
})
