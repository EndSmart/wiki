<template>
  <div class="search">
    <header class="page-header">
      <h2>搜索</h2>
    </header>

    <div class="search-box">
      <input 
        v-model="query" 
        @keyup.enter="handleSearch"
        placeholder="搜索文档、Session 或内容..."
        class="search-input"
      />
      <button class="btn-search" @click="handleSearch">🔍</button>
    </div>

    <div class="search-filters">
      <button 
        class="filter-btn" 
        :class="{ active: searchType === 'all' }"
        @click="searchType = 'all'"
      >
        全部
      </button>
      <button 
        class="filter-btn" 
        :class="{ active: searchType === 'document' }"
        @click="searchType = 'document'"
      >
        文档
      </button>
      <button 
        class="filter-btn" 
        :class="{ active: searchType === 'session' }"
        @click="searchType = 'session'"
      >
        Session
      </button>
      <button 
        class="filter-btn" 
        :class="{ active: searchType === 'block' }"
        @click="searchType = 'block'"
      >
        内容块
      </button>
    </div>

    <div class="search-results" v-if="results.length > 0">
      <div 
        v-for="result in results" 
        :key="`${result.type}-${result.id}`"
        class="result-item"
        @click="navigateToResult(result)"
      >
        <div class="result-header">
          <span class="result-type" :class="result.type">{{ result.type }}</span>
          <h3>{{ result.title }}</h3>
        </div>
        <p class="result-content" v-html="result.highlight || result.content"></p>
        <span class="result-score">相关度: {{ (result.score * 100).toFixed(0) }}%</span>
      </div>
    </div>

    <div class="empty" v-else-if="hasSearched">
      <p>未找到匹配的结果</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { searchApi } from '../api/search'
import type { SearchResult } from '../types'

const router = useRouter()
const query = ref('')
const searchType = ref('all')
const results = ref<SearchResult[]>([])
const hasSearched = ref(false)

async function handleSearch() {
  if (!query.value.trim()) return
  
  const res = await searchApi.search(query.value, searchType.value) as any
  if (res.code === 200) {
    results.value = res.data.results
    hasSearched.value = true
  }
}

function navigateToResult(result: SearchResult) {
  if (result.type === 'document' || result.type === 'block') {
    router.push(`/documents/${result.id}`)
  } else if (result.type === 'session') {
    router.push(`/sessions/${result.id}`)
  }
}
</script>

<style scoped>
.search {
  max-width: 800px;
}

.page-header {
  margin-bottom: 30px;
}

.page-header h2 {
  font-size: 28px;
  color: #1a1a2e;
}

.search-box {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.search-input {
  flex: 1;
  padding: 14px 20px;
  border: 2px solid #ddd;
  border-radius: 12px;
  font-size: 16px;
  transition: all 0.3s;
}

.search-input:focus {
  outline: none;
  border-color: #e94560;
}

.btn-search {
  padding: 14px 24px;
  background: #e94560;
  color: white;
  border: none;
  border-radius: 12px;
  cursor: pointer;
  font-size: 18px;
}

.search-filters {
  display: flex;
  gap: 10px;
  margin-bottom: 24px;
}

.filter-btn {
  padding: 8px 16px;
  background: white;
  border: 1px solid #ddd;
  border-radius: 20px;
  cursor: pointer;
  font-size: 13px;
  transition: all 0.3s;
}

.filter-btn:hover {
  border-color: #e94560;
}

.filter-btn.active {
  background: #e94560;
  color: white;
  border-color: #e94560;
}

.search-results {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.result-item {
  background: white;
  padding: 24px;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
}

.result-item:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
  transform: translateY(-2px);
}

.result-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.result-type {
  padding: 4px 10px;
  border-radius: 20px;
  font-size: 12px;
  text-transform: uppercase;
}

.result-type.document {
  background: #e3f2fd;
  color: #1976d2;
}

.result-type.session {
  background: #f3e5f5;
  color: #7b1fa2;
}

.result-type.block {
  background: #e8f5e9;
  color: #388e3c;
}

.result-header h3 {
  color: #1a1a2e;
  font-size: 16px;
}

.result-content {
  color: #666;
  font-size: 14px;
  line-height: 1.6;
  margin-bottom: 8px;
}

.result-score {
  font-size: 12px;
  color: #999;
}

.empty {
  text-align: center;
  padding: 60px;
  color: #999;
}
</style>
