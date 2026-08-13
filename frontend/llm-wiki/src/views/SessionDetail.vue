<template>
  <div class="session-detail" v-if="sessionStore.currentSession">
    <header class="page-header">
      <div class="header-left">
        <button class="btn-back" @click="$router.push('/sessions')">←</button>
        <div>
          <h2>{{ sessionStore.currentSession.title }}</h2>
          <p v-if="sessionStore.currentSession.description">{{ sessionStore.currentSession.description }}</p>
        </div>
      </div>
      <button class="btn-primary" @click="showCreateDoc = true">
        + 创建文档
      </button>
    </header>

    <div class="doc-list" v-if="documents.length > 0">
      <div 
        v-for="doc in documents" 
        :key="doc.id"
        class="doc-card"
        @click="$router.push(`/documents/${doc.id}`)"
      >
        <h3>{{ doc.title }}</h3>
        <p>{{ doc.content?.slice(0, 150) }}...</p>
        <div class="doc-meta">
          <span>{{ doc.word_count }} 字</span>
          <span :class="['status', doc.status]">{{ doc.status }}</span>
        </div>
      </div>
    </div>

    <div class="empty" v-else>
      <p>暂无文档，点击上方按钮创建</p>
    </div>

    <!-- 创建文档 Modal -->
    <div class="modal" v-if="showCreateDoc">
      <div class="modal-content">
        <h3>创建文档</h3>
        <input 
          v-model="newDoc.title" 
          placeholder="文档标题"
          class="input"
        />
        <textarea 
          v-model="newDoc.content" 
          placeholder="文档内容（Markdown）"
          class="input textarea"
          rows="6"
        ></textarea>
        <div class="modal-actions">
          <button class="btn-secondary" @click="showCreateDoc = false">取消</button>
          <button class="btn-primary" @click="handleCreateDoc">创建</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useSessionStore } from '../stores/session'
import { useDocumentStore } from '../stores/document'

const route = useRoute()
const sessionStore = useSessionStore()
const documentStore = useDocumentStore()
const sessionId = Number(route.params.id)

const showCreateDoc = ref(false)
const newDoc = ref({ title: '', content: '' })

const documents = computed(() => 
  documentStore.documents.filter(d => d.session_id === sessionId)
)

async function handleCreateDoc() {
  if (!newDoc.value.title.trim()) return
  await documentStore.createDocument({
    title: newDoc.value.title,
    content: newDoc.value.content,
    session_id: sessionId,
  })
  showCreateDoc.value = false
  newDoc.value = { title: '', content: '' }
}

onMounted(() => {
  sessionStore.fetchSession(sessionId)
  documentStore.fetchDocuments({ session_id: sessionId })
})
</script>

<style scoped>
.session-detail {
  max-width: 1200px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.btn-back {
  background: none;
  border: none;
  font-size: 20px;
  cursor: pointer;
  padding: 8px;
  border-radius: 8px;
}

.btn-back:hover {
  background: #f5f5f5;
}

.header-left h2 {
  color: #1a1a2e;
  font-size: 24px;
}

.header-left p {
  color: #666;
  margin-top: 4px;
}

.btn-primary {
  padding: 10px 24px;
  background: #e94560;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
}

.doc-list {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(350px, 1fr));
  gap: 20px;
}

.doc-card {
  background: white;
  padding: 24px;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.doc-card:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.doc-card h3 {
  color: #1a1a2e;
  margin-bottom: 12px;
}

.doc-card p {
  color: #666;
  font-size: 14px;
  margin-bottom: 16px;
}

.doc-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.doc-meta span:first-child {
  color: #999;
  font-size: 13px;
}

.status {
  padding: 4px 10px;
  border-radius: 20px;
  font-size: 12px;
  text-transform: uppercase;
}

.status.draft {
  background: #fff3e0;
  color: #f57c00;
}

.empty {
  text-align: center;
  padding: 60px;
  color: #999;
}

.modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  padding: 30px;
  border-radius: 12px;
  width: 500px;
  max-width: 90%;
}

.modal-content h3 {
  margin-bottom: 20px;
  color: #1a1a2e;
}

.input {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  margin-bottom: 16px;
  font-size: 14px;
}

.textarea {
  resize: vertical;
  font-family: monospace;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.btn-secondary {
  padding: 10px 20px;
  background: #f5f5f5;
  border: none;
  border-radius: 8px;
  cursor: pointer;
}
</style>
