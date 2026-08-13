import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { documentApi } from '../api/documents'
import type { DocumentResponse, DocumentCreate, DocumentUpdate } from '../types'

export const useDocumentStore = defineStore('document', () => {
  // State
  const documents = ref<DocumentResponse[]>([])
  const currentDocument = ref<DocumentResponse | null>(null)
  const loading = ref(false)
  const total = ref(0)

  // Getters
  const rootDocuments = computed(() => 
    documents.value.filter(d => !d.parent_id)
  )

  const assembledDocuments = computed(() =>
    documents.value.filter(d => d.is_assembled)
  )

  // Actions
  async function fetchDocuments(params?: { session_id?: number; status?: string; page?: number; page_size?: number }) {
    loading.value = true
    try {
      const res = await documentApi.list(params) as any
      if (res.code === 200) {
        documents.value = res.data.items
        total.value = res.data.total
      }
    } finally {
      loading.value = false
    }
  }

  async function createDocument(data: DocumentCreate) {
    const res = await documentApi.create(data) as any
    if (res.code === 200) {
      documents.value.unshift(res.data)
      return res.data
    }
    return null
  }

  async function fetchDocument(id: number) {
    const res = await documentApi.get(id) as any
    if (res.code === 200) {
      currentDocument.value = res.data
      return res.data
    }
    return null
  }

  async function updateDocument(id: number, data: DocumentUpdate) {
    const res = await documentApi.update(id, data) as any
    if (res.code === 200) {
      const index = documents.value.findIndex(d => d.id === id)
      if (index !== -1) {
        documents.value[index] = res.data
      }
      if (currentDocument.value?.id === id) {
        currentDocument.value = res.data
      }
      return res.data
    }
    return null
  }

  async function deleteDocument(id: number) {
    const res = await documentApi.delete(id) as any
    if (res.code === 200) {
      documents.value = documents.value.filter(d => d.id !== id)
    }
    return res
  }

  async function assembleDocument(id: number, documentIds: number[], title: string) {
    const res = await documentApi.assemble(id, { document_ids: documentIds, title }) as any
    if (res.code === 200) {
      const index = documents.value.findIndex(d => d.id === id)
      if (index !== -1) {
        documents.value[index] = res.data
      }
      return res.data
    }
    return null
  }

  async function exportDocument(id: number, format: string = 'markdown') {
    return await documentApi.export(id, format) as any
  }

  return {
    documents,
    currentDocument,
    loading,
    total,
    rootDocuments,
    assembledDocuments,
    fetchDocuments,
    createDocument,
    fetchDocument,
    updateDocument,
    deleteDocument,
    assembleDocument,
    exportDocument,
  }
})
