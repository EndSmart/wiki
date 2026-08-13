import { defineStore } from 'pinia'
import { ref } from 'vue'
import { tagApi } from '../api/tags'
import type { TagResponse, TagCreate } from '../types'

export const useTagStore = defineStore('tag', () => {
  // State
  const tags = ref<TagResponse[]>([])
  const loading = ref(false)

  // Actions
  async function fetchTags() {
    loading.value = true
    try {
      const res = await tagApi.list() as any
      if (Array.isArray(res)) {
        tags.value = res
      } else if (res.code === 200) {
        tags.value = res.data
      }
    } finally {
      loading.value = false
    }
  }

  async function createTag(data: TagCreate) {
    const res = await tagApi.create(data) as any
    if (res.code === 200) {
      tags.value.push(res.data)
      return res.data
    }
    return null
  }

  async function updateTag(id: number, data: TagCreate) {
    const res = await tagApi.update(id, data) as any
    if (res.code === 200) {
      const index = tags.value.findIndex(t => t.id === id)
      if (index !== -1) {
        tags.value[index] = res.data
      }
      return res.data
    }
    return null
  }

  async function deleteTag(id: number) {
    const res = await tagApi.delete(id) as any
    if (res.code === 200) {
      tags.value = tags.value.filter(t => t.id !== id)
    }
    return res
  }

  async function addTagToDocument(docId: number, tagId: number) {
    return await tagApi.addToDocument(docId, tagId) as any
  }

  async function removeTagFromDocument(docId: number, tagId: number) {
    return await tagApi.removeFromDocument(docId, tagId) as any
  }

  return {
    tags,
    loading,
    fetchTags,
    createTag,
    updateTag,
    deleteTag,
    addTagToDocument,
    removeTagFromDocument,
  }
})
