<template>
  <div class="home">
    <header class="hero">
      <h1>LLM Wiki</h1>
      <p class="subtitle">将大模型对话转化为结构化知识库</p>
    </header>
    
    <div class="stats">
      <div class="stat-card">
        <h3>{{ sessionStore.sessions.length }}</h3>
        <p>Sessions</p>
      </div>
      <div class="stat-card">
        <h3>{{ documentStore.documents.length }}</h3>
        <p>文档</p>
      </div>
      <div class="stat-card">
        <h3>{{ documentStore.assembledDocuments.length }}</h3>
        <p>组装文档</p>
      </div>
    </div>

    <div class="quick-actions">
      <h2>快速操作</h2>
      <div class="actions">
        <button class="action-btn" @click="$router.push('/sessions')">
          <span>💬</span>
          <span>管理 Sessions</span>
        </button>
        <button class="action-btn" @click="$router.push('/documents')">
          <span>📄</span>
          <span>查看文档</span>
        </button>
        <button class="action-btn" @click="$router.push('/import')">
          <span>📥</span>
          <span>导入内容</span>
        </button>
        <button class="action-btn" @click="$router.push('/assemble')">
          <span>🧩</span>
          <span>组装文档</span>
        </button>
      </div>
    </div>

    <div class="recent-docs" v-if="documentStore.documents.length > 0">
      <h2>最近文档</h2>
      <div class="doc-list">
        <div 
          v-for="doc in recentDocuments" 
          :key="doc.id"
          class="doc-item"
          @click="$router.push(`/documents/${doc.id}`)"
        >
          <h4>{{ doc.title }}</h4>
          <p>{{ doc.content?.slice(0, 100) }}...</p>
          <span class="date">{{ formatDate(doc.created_at) }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { useSessionStore } from '../stores/session'
import { useDocumentStore } from '../stores/document'

const sessionStore = useSessionStore()
const documentStore = useDocumentStore()

const recentDocuments = computed(() => 
  documentStore.documents.slice(0, 5)
)

function formatDate(date: string) {
  return new Date(date).toLocaleDateString('zh-CN')
}

onMounted(() => {
  sessionStore.fetchSessions()
  documentStore.fetchDocuments()
})
</script>

<style scoped>
.home {
  max-width: 1200px;
  margin: 0 auto;
}

.hero {
  text-align: center;
  padding: 40px 0;
}

.hero h1 {
  font-size: 42px;
  color: #1a1a2e;
  margin-bottom: 10px;
}

.subtitle {
  font-size: 18px;
  color: #666;
}

.stats {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin: 30px 0;
}

.stat-card {
  background: white;
  padding: 30px;
  border-radius: 12px;
  text-align: center;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.stat-card h3 {
  font-size: 36px;
  color: #e94560;
  margin-bottom: 8px;
}

.stat-card p {
  color: #666;
}

.quick-actions {
  margin: 40px 0;
}

.quick-actions h2 {
  margin-bottom: 20px;
  color: #1a1a2e;
}

.actions {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.action-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  padding: 30px;
  background: white;
  border: 2px solid #eee;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
}

.action-btn:hover {
  border-color: #e94560;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(233, 69, 96, 0.1);
}

.action-btn span:first-child {
  font-size: 32px;
}

.recent-docs {
  margin-top: 40px;
}

.recent-docs h2 {
  margin-bottom: 20px;
  color: #1a1a2e;
}

.doc-list {
  display: grid;
  gap: 16px;
}

.doc-item {
  background: white;
  padding: 20px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.doc-item:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
}

.doc-item h4 {
  color: #1a1a2e;
  margin-bottom: 8px;
}

.doc-item p {
  color: #666;
  font-size: 14px;
  margin-bottom: 8px;
}

.date {
  color: #999;
  font-size: 12px;
}
</style>
