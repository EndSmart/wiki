<template>
  <div class="sessions">
    <header class="page-header">
      <h2>Sessions</h2>
      <button class="btn-primary" @click="showCreateModal = true">
        + 新建 Session
      </button>
    </header>

    <div class="session-list" v-if="sessionStore.sessions.length > 0">
      <div 
        v-for="session in sessionStore.sessions" 
        :key="session.id"
        class="session-card"
        @click="$router.push(`/sessions/${session.id}`)"
      >
        <div class="session-info">
          <h3>{{ session.title }}</h3>
          <p v-if="session.description">{{ session.description }}</p>
          <div class="meta">
            <span class="badge" :class="session.status">{{ session.status }}</span>
            <span class="docs-count">{{ session.document_count }} 个文档</span>
          </div>
        </div>
        <div class="session-actions" @click.stop>
          <button class="btn-icon" @click="handleDelete(session.id)">🗑️</button>
        </div>
      </div>
    </div>

    <div class="empty" v-else>
      <p>暂无 Session，点击上方按钮创建</p>
    </div>

    <!-- 创建 Modal -->
    <div class="modal" v-if="showCreateModal">
      <div class="modal-content">
        <h3>新建 Session</h3>
        <input 
          v-model="newSession.title" 
          placeholder="Session 标题"
          class="input"
        />
        <textarea 
          v-model="newSession.description" 
          placeholder="描述（可选）"
          class="input textarea"
          rows="3"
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
import { useSessionStore } from '../stores/session'

const sessionStore = useSessionStore()
const showCreateModal = ref(false)
const newSession = ref({
  title: '',
  description: '',
})

async function handleCreate() {
  if (!newSession.value.title.trim()) return
  await sessionStore.createSession(newSession.value)
  showCreateModal.value = false
  newSession.value = { title: '', description: '' }
}

async function handleDelete(id: number) {
  if (confirm('确定要删除这个 Session 吗？')) {
    await sessionStore.deleteSession(id)
  }
}

onMounted(() => {
  sessionStore.fetchSessions()
})
</script>

<style scoped>
.sessions {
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
  transition: all 0.3s;
}

.btn-primary:hover {
  background: #d63850;
}

.session-list {
  display: grid;
  gap: 16px;
}

.session-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: white;
  padding: 24px;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.session-card:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
  transform: translateY(-2px);
}

.session-info h3 {
  color: #1a1a2e;
  margin-bottom: 8px;
}

.session-info p {
  color: #666;
  font-size: 14px;
  margin-bottom: 12px;
}

.meta {
  display: flex;
  gap: 12px;
  align-items: center;
}

.badge {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  text-transform: uppercase;
}

.badge.active {
  background: #e3f2fd;
  color: #1976d2;
}

.badge.archived {
  background: #f5f5f5;
  color: #666;
}

.docs-count {
  font-size: 13px;
  color: #999;
}

.btn-icon {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 18px;
  padding: 8px;
  border-radius: 8px;
  transition: all 0.3s;
}

.btn-icon:hover {
  background: #f5f5f5;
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
  font-size: 14px;
}

.btn-secondary:hover {
  background: #e0e0e0;
}
</style>
