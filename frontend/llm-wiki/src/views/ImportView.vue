<template>
  <div class="import-page">
    <header class="page-header">
      <h2>导入内容</h2>
      <p class="subtitle">从 HTML、Markdown 或纯文本导入对话内容</p>
    </header>

    <div class="import-tabs">
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'html' }"
        @click="activeTab = 'html'"
      >
        📄 HTML 文件
      </button>
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'markdown' }"
        @click="activeTab = 'markdown'"
      >
        📝 Markdown
      </button>
      <button 
        class="tab-btn" 
        :class="{ active: activeTab === 'text' }"
        @click="activeTab = 'text'"
      >
        📃 纯文本
      </button>
    </div>

    <div class="import-content">
      <!-- HTML 导入 -->
      <div v-if="activeTab === 'html'" class="import-panel">
        <div class="upload-area" @click="triggerHtmlUpload">
          <input 
            ref="htmlInput"
            type="file" 
            accept=".html,.htm" 
            style="display: none"
            @change="handleHtmlFile"
          />
          <span class="upload-icon">📁</span>
          <p>点击上传 HTML 文件</p>
          <p class="hint">支持 ChatGPT、Claude 等导出格式</p>
        </div>
      </div>

      <!-- Markdown 导入 -->
      <div v-if="activeTab === 'markdown'" class="import-panel">
        <div class="upload-area" @click="triggerMdUpload">
          <input 
            ref="mdInput"
            type="file" 
            accept=".md,.markdown" 
            style="display: none"
            @change="handleMdFile"
          />
          <span class="upload-icon">📁</span>
          <p>点击上传 Markdown 文件</p>
        </div>
      </div>

      <!-- 纯文本导入 -->
      <div v-if="activeTab === 'text'" class="import-panel">
        <input 
          v-model="textTitle" 
          placeholder="Session 标题"
          class="input"
        />
        <textarea 
          v-model="textContent" 
          placeholder="粘贴文本内容..."
          class="input textarea"
          rows="10"
        ></textarea>
        <button class="btn-primary" @click="handleTextImport" :disabled="isImporting">
          {{ isImporting ? '导入中...' : '导入文本' }}
        </button>
      </div>
    </div>

    <!-- 导入结果 -->
    <div class="import-result" v-if="importResult">
      <h3>导入成功</h3>
      <p>Session: {{ importResult.title }}</p>
      <p>Block 数量: {{ importResult.block_count }}</p>
      <button class="btn-primary" @click="viewDocument(importResult.document_id)">
        查看文档
      </button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { importApi } from '../api/import'

const router = useRouter()
const activeTab = ref('html')
const textTitle = ref('')
const textContent = ref('')
const isImporting = ref(false)
const importResult = ref<any>(null)
const htmlInput = ref<HTMLInputElement | null>(null)
const mdInput = ref<HTMLInputElement | null>(null)

function triggerHtmlUpload() {
  htmlInput.value?.click()
}

function triggerMdUpload() {
  mdInput.value?.click()
}

async function handleHtmlFile(event: Event) {
  const file = (event.target as HTMLInputElement).files?.[0]
  if (!file) return
  
  isImporting.value = true
  try {
    const res = await importApi.importHtml(file, file.name.replace('.html', '')) as any
    if (res.code === 200) {
      importResult.value = res.data
    }
  } finally {
    isImporting.value = false
  }
}

async function handleMdFile(event: Event) {
  const file = (event.target as HTMLInputElement).files?.[0]
  if (!file) return
  
  isImporting.value = true
  try {
    const res = await importApi.importMarkdown(file, file.name.replace('.md', '')) as any
    if (res.code === 200) {
      importResult.value = res.data
    }
  } finally {
    isImporting.value = false
  }
}

async function handleTextImport() {
  if (!textContent.value.trim()) return
  
  isImporting.value = true
  try {
    const res = await importApi.importText(textContent.value, textTitle.value || 'Imported Text') as any
    if (res.code === 200) {
      importResult.value = res.data
    }
  } finally {
    isImporting.value = false
  }
}

function viewDocument(id: number) {
  router.push(`/documents/${id}`)
}
</script>

<style scoped>
.import-page {
  max-width: 800px;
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

.import-tabs {
  display: flex;
  gap: 12px;
  margin-bottom: 24px;
}

.tab-btn {
  padding: 12px 24px;
  background: white;
  border: 2px solid #eee;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s;
}

.tab-btn:hover {
  border-color: #e94560;
}

.tab-btn.active {
  background: #e94560;
  color: white;
  border-color: #e94560;
}

.import-content {
  background: white;
  border-radius: 12px;
  padding: 30px;
}

.upload-area {
  border: 2px dashed #ddd;
  border-radius: 12px;
  padding: 60px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
}

.upload-area:hover {
  border-color: #e94560;
  background: #fff0f2;
}

.upload-icon {
  font-size: 48px;
  display: block;
  margin-bottom: 16px;
}

.upload-area p {
  color: #1a1a2e;
  font-size: 16px;
  margin-bottom: 8px;
}

.hint {
  color: #999;
  font-size: 13px;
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

.btn-primary {
  padding: 12px 24px;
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

.import-result {
  margin-top: 30px;
  background: #e8f5e9;
  padding: 24px;
  border-radius: 12px;
}

.import-result h3 {
  color: #388e3c;
  margin-bottom: 12px;
}

.import-result p {
  color: #666;
  margin-bottom: 8px;
}
</style>
