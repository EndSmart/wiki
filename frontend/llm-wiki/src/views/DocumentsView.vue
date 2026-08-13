<template>
  <div class="documents">
    <header class="page-header">
      <h2>文档</h2>
      <button class="btn-primary" @click="showCreateModal = true">
        + 新建文档
      </button>
    </header>

    <div class="doc-grid" v-if="documentStore.documents.length > 0">
      <div 
        v-for="doc in documentStore.documents" 
        :key="doc.id"
        class="doc-card"
        @click="$router.push(`/documents/${doc.id}`)"
      >
        <div class="doc-header">
          <h3>{{ doc.title }}</h3>
          <span v-if="doc.is_assembled" class="badge assembled">组装</span>
        </div>
        <p class="doc-preview">{{ doc.content?.slice(0, 150) }}...</p>
        <div class="doc-footer">
          <span class="word-count">{{ doc.word_count }} 字</span>
          <span class="status" :class="doc.status">{{ doc.status }}</span>
        </div>
      </div>
    </div>

    <div class="empty" v-else>
      <p>暂无文档</p>
    </div>

    <!-- 创建 Modal -->
    <div class="modal" v-if="showCreateModal">
      <div class="modal-content">
        <h3>新建文档</h3>
        <input 
          v-model="newDoc.title" 
          placeholder="文档标题"
          class="input"
        />
        <select v-model="newDoc.session_id" class="input">
          <option value="">选择 Session</option>
          <option v-for="s in sessionStore.sessions" :key="s.id" :value="s.id">
            {{ s.title }}
          </option>
        </select>
        <textarea 
          v-model="newDoc.content" 
          placeholder="文档内容（Markdown）"
          class="input textarea"
          rows="6"
        ></textarea>
        <div class="modal-actions">
          <button class="btn-secondary" @click="showCreateModal = false">取消</button>
          <button class="btn-primary" @click="handleCreate">创建</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useDocumentStore } from '../stores/document'
import { useSessionStore } from '../stores/session'

const documentStore = useDocumentStore()
const sessionStore = useSessionStore()
const showCreateModal = ref(false)
const newDoc = ref({
  title: '',
  content: '',
  session_id: '',
})

async function handleCreate() {
  if (!newDoc.value.title.trim() || !newDoc.value.session_id) return
  await documentStore.createDocument({
    title: newDoc.value.title,
    content: newDoc.value.content,
    session_id: Number(newDoc.value.session_id),
  })
  showCreateModal.value = false
  newDoc.value = { title: '', content: '', session_id: '' }
}

onMounted(() => {
  documentStore.fetchDocuments()
  sessionStore.fetchSessions()
})
</script>

<style scoped>
.documents {
  max-width: 1200px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
}

.page-header h2 {
  font-size: 28px;
  color: #1a1a2e;
}

.btn-primary {
  padding: 10px 24px;
  background: #e94560;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
}

.doc-grid {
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
  transform: translateY(-2px);
}

.doc-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.doc-header h3 {
  color: #1a1a2e;
  font-size: 18px;
}

.badge {
  padding: 4px 10px;
  border-radius: 20px;
  font-size: 12px;
}

.badge.assembled {
  background: #e3f2fd;
  color: #1976d2;
}

.doc-preview {
  color: #666;
  font-size: 14px;
  line-height: 1.6;
  margin-bottom: 16px;
  min-height: 60px;
}

.doc-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.word-count {
  font-size: 13px;
  color: #999;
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

.status.published {
  background: #e8f5e9;
  color: #388e3c;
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

.input:focus {
  outline: none;
  border-color: #e94560;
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
