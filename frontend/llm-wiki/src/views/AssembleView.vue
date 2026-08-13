<template>
  <div class="assemble">
    <header class="page-header">
      <h2>文档组装</h2>
      <p class="subtitle">选择多个文档，组装成一个新的结构化文档</p>
    </header>

    <div class="assemble-workspace">
      <div class="source-panel">
        <h3>可用文档</h3>
        <div class="doc-list">
          <div 
            v-for="doc in documentStore.documents.filter(d => !selectedIds.includes(d.id))" 
            :key="doc.id"
            class="doc-item"
            @click="addToSelection(doc.id)"
          >
            <h4>{{ doc.title }}</h4>
            <p>{{ doc.content?.slice(0, 80) }}...</p>
          </div>
        </div>
      </div>

      <div class="arrow">→</div>

      <div class="target-panel">
        <h3>已选文档</h3>
        <div class="selected-list">
          <div 
            v-for="(id, index) in selectedIds" 
            :key="id"
            class="selected-item"
          >
            <span class="order">{{ index + 1 }}</span>
            <span class="title">{{ getDocTitle(id) }}</span>
            <button class="btn-remove" @click="removeFromSelection(id)">×</button>
          </div>
        </div>

        <div class="assemble-form" v-if="selectedIds.length > 0">
          <input 
            v-model="assembleTitle" 
            placeholder="新文档标题"
            class="input"
          />
          <button class="btn-primary" @click="handleAssemble" :disabled="isAssembling">
            {{ isAssembling ? '组装中...' : '开始组装' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useDocumentStore } from '../stores/document'
import { useRouter } from 'vue-router'

const documentStore = useDocumentStore()
const router = useRouter()

const selectedIds = ref<number[]>([])
const assembleTitle = ref('')
const isAssembling = ref(false)

function addToSelection(id: number) {
  if (!selectedIds.value.includes(id)) {
    selectedIds.value.push(id)
  }
}

function removeFromSelection(id: number) {
  selectedIds.value = selectedIds.value.filter(i => i !== id)
}

function getDocTitle(id: number): string {
  const doc = documentStore.documents.find(d => d.id === id)
  return doc?.title || `文档 #${id}`
}

async function handleAssemble() {
  if (selectedIds.value.length < 2) {
    alert('请至少选择两个文档')
    return
  }
  if (!assembleTitle.value.trim()) {
    alert('请输入新文档标题')
    return
  }
  
  isAssembling.value = true
  try {
    // 创建一个新文档作为组装目标
    const newDoc = await documentStore.createDocument({
      title: assembleTitle.value,
      content: '',
      session_id: documentStore.documents.find(d => d.id === selectedIds.value[0])?.session_id || 1,
    })
    
    if (newDoc) {
      await documentStore.assembleDocument(newDoc.id, selectedIds.value, assembleTitle.value)
      router.push(`/documents/${newDoc.id}`)
    }
  } finally {
    isAssembling.value = false
  }
}

onMounted(() => {
  documentStore.fetchDocuments()
})
</script>

<style scoped>
.assemble {
  max-width: 1200px;
}

.page-header {
  margin-bottom: 30px;
}

.page-header h2 {
  font-size: 28px;
  color: #1a1a2e;
}

.subtitle {
  color: #666;
  margin-top: 8px;
}

.assemble-workspace {
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  gap: 20px;
  align-items: start;
}

.source-panel,
.target-panel {
  background: white;
  border-radius: 12px;
  padding: 24px;
  min-height: 500px;
}

.source-panel h3,
.target-panel h3 {
  margin-bottom: 16px;
  color: #1a1a2e;
  font-size: 18px;
}

.doc-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.doc-item {
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
  border: 2px solid transparent;
}

.doc-item:hover {
  border-color: #e94560;
  background: #fff0f2;
}

.doc-item h4 {
  color: #1a1a2e;
  margin-bottom: 4px;
  font-size: 14px;
}

.doc-item p {
  color: #999;
  font-size: 13px;
}

.arrow {
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  color: #e94560;
  align-self: center;
}

.selected-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin-bottom: 20px;
  min-height: 200px;
}

.selected-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  background: #e3f2fd;
  border-radius: 8px;
}

.order {
  width: 24px;
  height: 24px;
  background: #e94560;
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: 600;
}

.title {
  flex: 1;
  color: #1a1a2e;
  font-size: 14px;
}

.btn-remove {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  border: none;
  background: #ffebee;
  color: #e94560;
  cursor: pointer;
  font-size: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.assemble-form {
  border-top: 1px solid #eee;
  padding-top: 20px;
}

.input {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  margin-bottom: 12px;
  font-size: 14px;
}

.input:focus {
  outline: none;
  border-color: #e94560;
}

.btn-primary {
  width: 100%;
  padding: 12px;
  background: #e94560;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s;
}

.btn-primary:hover {
  background: #d63850;
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>
