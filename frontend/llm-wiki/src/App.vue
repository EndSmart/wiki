<template>
  <div class="app">
    <aside class="sidebar" v-if="authStore.isLoggedIn">
      <div class="logo">
        <h1>LLM Wiki</h1>
      </div>
      <nav class="nav">
        <router-link to="/" class="nav-item" active-class="active">
          <span class="icon">🏠</span>
          <span>首页</span>
        </router-link>
        <router-link to="/sessions" class="nav-item" active-class="active">
          <span class="icon">💬</span>
          <span>Sessions</span>
        </router-link>
        <router-link to="/documents" class="nav-item" active-class="active">
          <span class="icon">📄</span>
          <span>文档</span>
        </router-link>
        <router-link to="/assemble" class="nav-item" active-class="active">
          <span class="icon">🧩</span>
          <span>组装</span>
        </router-link>
        <router-link to="/import" class="nav-item" active-class="active">
          <span class="icon">📥</span>
          <span>导入</span>
        </router-link>
        <router-link to="/search" class="nav-item" active-class="active">
          <span class="icon">🔍</span>
          <span>搜索</span>
        </router-link>
        <router-link to="/tags" class="nav-item" active-class="active">
          <span class="icon">🏷️</span>
          <span>标签</span>
        </router-link>
        <router-link to="/graph" class="nav-item" active-class="active">
          <span class="icon">🕸️</span>
          <span>知识图谱</span>
        </router-link>
      </nav>
      
      <div class="user-section">
        <div class="user-info">
          <span class="user-name">{{ authStore.user?.username }}</span>
        </div>
        <button class="btn-logout" @click="handleLogout">退出</button>
      </div>
    </aside>
    <main class="main" :class="{ full: !authStore.isLoggedIn }">
      <router-view />
    </main>
  </div>
</template>

<script setup lang="ts">
import { onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from './stores/auth'

const router = useRouter()
const authStore = useAuthStore()

function handleLogout() {
  authStore.logout()
  router.push('/login')
}

onMounted(() => {
  authStore.init()
})
</script>

<style scoped>
.app {
  display: flex;
  min-height: 100vh;
}

.sidebar {
  width: 200px;
  background: #1a1a2e;
  color: white;
  padding: 20px;
  position: fixed;
  height: 100vh;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
}

.logo h1 {
  font-size: 20px;
  margin-bottom: 30px;
  color: #e94560;
}

.nav {
  display: flex;
  flex-direction: column;
  gap: 8px;
  flex: 1;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  border-radius: 8px;
  color: #a0a0a0;
  text-decoration: none;
  transition: all 0.3s;
}

.nav-item:hover,
.nav-item.active {
  background: #16213e;
  color: white;
}

.icon {
  font-size: 18px;
}

.user-section {
  margin-top: auto;
  padding-top: 20px;
  border-top: 1px solid #16213e;
}

.user-info {
  padding: 12px;
  margin-bottom: 8px;
}

.user-name {
  font-weight: 500;
  color: white;
}

.btn-logout {
  width: 100%;
  padding: 10px;
  background: transparent;
  border: 1px solid #e94560;
  color: #e94560;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
}

.btn-logout:hover {
  background: #e94560;
  color: white;
}

.main {
  flex: 1;
  margin-left: 200px;
  padding: 30px;
  background: #f5f5f5;
  min-height: 100vh;
}

.main.full {
  margin-left: 0;
}
</style>
