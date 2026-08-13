<template>
  <div class="document-editor" v-if="documentStore.currentDocument">
    <header class="editor-header">
      <div class="header-left">
        <button class="btn-back" @click="$router.push('/documents')">←</button>
        <h2>{{ documentStore.currentDocument.title }}</h2>
      </div>
      <div class="header-actions">
        <button class="btn-action" @click="showAISummary = true" :disabled="aiLoading">
          🤖 {{ aiLoading ? '分析中...' : 'AI摘要' }}
        </button>
        <button class="btn-action" @click="speakDocument" :disabled="isSpeaking">
          🔊 {{ isSpeaking ? '朗读中...' : '朗读' }}
        </button>
        <button class="btn-action" @click="showExport = true">📤 导出</button>
        <button class="btn-action" @click="handleSave">💾 保存</button>
      </div>
    </header>

    <div class="editor-meta">
      <div class="document-tags">
        <span class="tags-label">标签：</span>
        <span 
          v-for="tag in currentTags" 
          :key="tag.id"
          class="doc-tag"
          :style="{ background: tag.color + '20', color: tag.color, borderColor: tag.color }"
        >
          {{ tag.name }}
          <button class="tag-remove" @click="removeTag(tag.id)">×</button>
        </span>
        <button class="btn-add-tag" @click="showTagModal = true">+ 添加标签</button>
      </div>
    </div>

    <div class="editor-body">
      <div class="editor-pane">
        <input 
          v-model="editTitle" 
          class="title-input"
          placeholder="文档标题"
        />
        <textarea 
          v-model="editContent" 
          class="content-input"
          placeholder="使用 Markdown 编写文档..."
          @input="updatePreview"
        ></textarea>
      </div>
      <div class="preview-pane">
        <div class="preview-header">预览</div>
        <div class="preview-content" v-html="previewHtml"></div>
      </div>
    </div>

    <!-- 导出 Modal -->
    <div class="modal" v-if="showExport">
      <div class="modal-content">
        <h3>导出文档</h3>
        <div class="export-options">
          <button class="export-btn" @click="exportDoc('markdown')">
            <span>📝</span>
            <span>Markdown</span>
          </button>
          <button class="export-btn" @click="exportDoc('html')">
            <span>🌐</span>
            <span>HTML</span>
          </button>
          <button class="export-btn" @click="exportDoc('json')">
            <span>📋</span>
            <span>JSON</span>
          </button>
          <button class="export-btn" @click="exportDoc('pdf')">
            <span>📕</span>
            <span>PDF</span>
          </button>
        </div>
        <button class="btn-secondary" @click="showExport = false">关闭</button>
      </div>
    </div>

    <!-- 标签 Modal -->
    <div class="modal" v-if="showTagModal">
      <div class="modal-content tag-modal">
        <h3>管理标签</h3>
        <div class="available-tags" v-if="tagStore.tags.length > 0">
          <button 
            v-for="tag in availableTags" 
            :key="tag.id"
            class="tag-option"
            :class="{ selected: isTagSelected(tag.id) }"
            :style="{ 
              background: isTagSelected(tag.id) ? tag.color : tag.color + '20',
              color: isTagSelected(tag.id) ? 'white' : tag.color,
              borderColor: tag.color 
            }"
            @click="toggleTag(tag.id)"
          >
            {{ tag.name }}
          </button>
        </div>
        <div class="empty-tags" v-else>
          <p>暂无可用标签，请先前往标签管理页面创建</p>
        </div>
        <button class="btn-secondary" @click="showTagModal = false">关闭</button>
      </div>
    </div>

    <!-- AI 摘要 Modal -->
    <div class="modal" v-if="showAISummary">
      <div class="modal-content ai-modal">
        <h3>🤖 AI 文档摘要</h3>
        <div class="ai-status" v-if="aiStatus">
          <span class="status-badge" :class="aiStatus.source">
            {{ aiStatus.available ? 'LLM 模式' : '本地规则模式' }}
          </span>
        </div>
        <div class="ai-content" v-if="aiResult">
          <div class="ai-section">
            <h4>摘要</h4>
            <p>{{ aiResult.summary }}</p>
          </div>
          <div class="ai-section" v-if="aiResult.keywords?.length > 0">
            <h4>关键词</h4>
            <div class="keyword-list">
              <span v-for="(kw, idx) in aiResult.keywords" :key="idx" class="keyword-tag">{{ kw }}</span>
            </div>
          </div>
          <div class="ai-section" v-if="aiResult.key_points?.length > 0">
            <h4>关键要点</h4>
            <ul>
              <li v-for="(point, idx) in aiResult.key_points" :key="idx">{{ point }}</li>
            </ul>
          </div>
        </div>
        <div class="ai-loading" v-else-if="aiLoading">
          <p>正在分析文档内容...</p>
        </div>
        <div class="ai-actions">
          <button class="btn-secondary" @click="showAISummary = false">关闭</button>
          <button class="btn-primary" @click="generateSummary" :disabled="aiLoading">重新生成</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import { useDocumentStore } from '../stores/document'
import { useTagStore } from '../stores/tag'
import { ttsApi } from '../api/tts'
import { aiApi } from '../api/ai'
import { marked } from 'marked'

const route = useRoute()
const documentStore = useDocumentStore()
const tagStore = useTagStore()
const docId = Number(route.params.id)

const editTitle = ref('')
const editContent = ref('')
const previewHtml = ref('')
const showExport = ref(false)
const showTagModal = ref(false)
const showAISummary = ref(false)
const isSpeaking = ref(false)
const aiLoading = ref(false)
const aiResult = ref<any>(null)
const aiStatus = ref<any>(null)

const currentTags = computed(() => documentStore.currentDocument?.tags || [])

const availableTags = computed(() => tagStore.tags)

function isTagSelected(tagId: number) {
  return currentTags.value.some(t => t.id === tagId)
}

async function toggleTag(tagId: number) {
  if (isTagSelected(tagId)) {
    await tagStore.removeTagFromDocument(docId, tagId)
  } else {
    await tagStore.addTagToDocument(docId, tagId)
  }
  // 刷新文档以获取最新标签
  await documentStore.fetchDocument(docId)
}

async function removeTag(tagId: number) {
  await tagStore.removeTagFromDocument(docId, tagId)
  await documentStore.fetchDocument(docId)
}

async function generateSummary() {
  aiLoading.value = true
  try {
    const [statusRes, summaryRes] = await Promise.all([
      aiApi.status(),
      aiApi.summarize(docId),
    ])
    aiStatus.value = statusRes.data
    aiResult.value = summaryRes.data
  } catch (e) {
    console.error('AI summary error:', e)
    alert('生成摘要失败')
  } finally {
    aiLoading.value = false
  }
}

async function loadDocument() {
  await documentStore.fetchDocument(docId)
  if (documentStore.currentDocument) {
    editTitle.value = documentStore.currentDocument.title
    editContent.value = documentStore.currentDocument.content || ''
    updatePreview()
  }
}

async function updatePreview() {
  previewHtml.value = await marked(editContent.value || '')
}

async function handleSave() {
  await documentStore.updateDocument(docId, {
    title: editTitle.value,
    content: editContent.value,
  })
  alert('保存成功')
}

async function speakDocument() {
  if (isSpeaking.value) return
  const text = editContent.value.slice(0, 5000)
  if (!text.trim()) return
  
  isSpeaking.value = true
  try {
    // 使用浏览器内置 TTS
    if ('speechSynthesis' in window) {
      const utterance = new SpeechSynthesisUtterance(text)
      utterance.lang = 'zh-CN'
      utterance.rate = 1.0
      utterance.onend = () => {
        isSpeaking.value = false
      }
      speechSynthesis.speak(utterance)
    } else {
      // 后备：使用后端 TTS
      const res = await ttsApi.speak(text) as any
      const audio = new Audio(URL.createObjectURL(res))
      audio.onended = () => { isSpeaking.value = false }
      audio.play()
    }
  } catch (e) {
    console.error('TTS error:', e)
    isSpeaking.value = false
  }
}

async function exportDoc(format: string) {
  try {
    const res = await documentStore.exportDocument(docId, format)
    
    if (format === 'pdf') {
      // PDF 是 blob 响应
      const blob = res as Blob
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = `${editTitle.value || 'document'}.pdf`
      a.click()
      URL.revokeObjectURL(url)
    } else if (res.code === 200) {
      const data = res.data
      const blob = new Blob([data.content], { type: data.content_type })
      const url = URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = data.filename
      a.click()
      URL.revokeObjectURL(url)
    }
  } catch (e) {
    console.error('Export error:', e)
    alert('导出失败')
  }
  showExport.value = false
}

onMounted(() => {
  loadDocument()
  tagStore.fetchTags()
})
</script>

<style scoped>
.document-editor {
  height: calc(100vh - 60px);
  display: flex;
  flex-direction: column;
}

.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 0;
  border-bottom: 1px solid #eee;
  margin-bottom: 20px;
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
  transition: all 0.3s;
}

.btn-back:hover {
  background: #f5f5f5;
}

.header-left h2 {
  color: #1a1a2e;
  font-size: 20px;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.btn-action {
  padding: 8px 16px;
  background: white;
  border: 1px solid #ddd;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s;
}

.btn-action:hover {
  border-color: #e94560;
  color: #e94560;
}

.btn-action:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.editor-body {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
  flex: 1;
  overflow: hidden;
}

.editor-pane,
.preview-pane {
  background: white;
  border-radius: 12px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.title-input {
  padding: 16px 20px;
  border: none;
  border-bottom: 1px solid #eee;
  font-size: 20px;
  font-weight: 600;
  color: #1a1a2e;
}

.title-input:focus {
  outline: none;
}

.content-input {
  flex: 1;
  padding: 20px;
  border: none;
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 14px;
  line-height: 1.8;
  resize: none;
}

.content-input:focus {
  outline: none;
}

.preview-header {
  padding: 16px 20px;
  border-bottom: 1px solid #eee;
  font-weight: 600;
  color: #666;
  font-size: 14px;
}

.preview-content {
  flex: 1;
  padding: 20px;
  overflow-y: auto;
  line-height: 1.8;
}

.preview-content :deep(h1) { font-size: 28px; margin-bottom: 16px; }
.preview-content :deep(h2) { font-size: 24px; margin: 24px 0 16px; }
.preview-content :deep(h3) { font-size: 20px; margin: 20px 0 12px; }
.preview-content :deep(p) { margin-bottom: 12px; }
.preview-content :deep(code) { 
  background: #f5f5f5; 
  padding: 2px 6px; 
  border-radius: 4px; 
  font-family: monospace; 
}
.preview-content :deep(pre) { 
  background: #f5f5f5; 
  padding: 16px; 
  border-radius: 8px; 
  overflow-x: auto; 
  margin: 16px 0;
}
.preview-content :deep(pre code) { padding: 0; background: none; }
.preview-content :deep(ul), .preview-content :deep(ol) { margin: 12px 0; padding-left: 24px; }
.preview-content :deep(blockquote) { 
  border-left: 4px solid #e94560; 
  padding-left: 16px; 
  margin: 16px 0; 
  color: #666; 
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
  width: 400px;
  max-width: 90%;
}

.modal-content h3 {
  margin-bottom: 20px;
  color: #1a1a2e;
}

.export-options {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 20px;
}

.export-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
  padding: 20px;
  background: #f5f5f5;
  border: 2px solid transparent;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
}

.export-btn:hover {
  border-color: #e94560;
  background: #fff0f2;
}

.export-btn span:first-child {
  font-size: 24px;
}

.btn-secondary {
  padding: 10px 20px;
  background: #f5f5f5;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  width: 100%;
}

.editor-meta {
  background: white;
  padding: 16px 20px;
  border-radius: 12px;
  margin-bottom: 20px;
}

.document-tags {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
}

.tags-label {
  color: #666;
  font-size: 14px;
}

.doc-tag {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 13px;
  border: 1px solid;
}

.tag-remove {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 14px;
  padding: 0;
  width: 16px;
  height: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: all 0.3s;
}

.tag-remove:hover {
  background: rgba(0,0,0,0.1);
}

.btn-add-tag {
  padding: 6px 12px;
  background: #f5f5f5;
  border: 1px dashed #ddd;
  border-radius: 20px;
  cursor: pointer;
  font-size: 13px;
  color: #666;
  transition: all 0.3s;
}

.btn-add-tag:hover {
  border-color: #e94560;
  color: #e94560;
}

.tag-modal .available-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin-bottom: 20px;
  max-height: 300px;
  overflow-y: auto;
}

.tag-option {
  padding: 8px 16px;
  border: 1px solid;
  border-radius: 20px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s;
}

.tag-option:hover {
  opacity: 0.8;
}

.empty-tags {
  text-align: center;
  padding: 30px;
  color: #999;
  margin-bottom: 20px;
}

.ai-modal {
  width: 500px;
  max-width: 90%;
}

.ai-status {
  margin-bottom: 16px;
}

.status-badge {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
}

.status-badge.llm {
  background: #e3f2fd;
  color: #1976d2;
}

.status-badge.local {
  background: #fff3e0;
  color: #f57c00;
}

.ai-content {
  max-height: 400px;
  overflow-y: auto;
  margin-bottom: 20px;
}

.ai-section {
  margin-bottom: 20px;
}

.ai-section h4 {
  color: #1a1a2e;
  margin-bottom: 10px;
  font-size: 15px;
}

.ai-section p {
  color: #666;
  line-height: 1.7;
  font-size: 14px;
}

.ai-section ul {
  padding-left: 20px;
}

.ai-section li {
  color: #666;
  margin-bottom: 6px;
  font-size: 14px;
}

.keyword-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.keyword-tag {
  padding: 4px 10px;
  background: #e3f2fd;
  color: #1976d2;
  border-radius: 20px;
  font-size: 13px;
}

.ai-loading {
  text-align: center;
  padding: 40px;
  color: #999;
}

.ai-actions {
  display: flex;
  gap: 12px;
}

.ai-actions .btn-secondary,
.ai-actions .btn-primary {
  flex: 1;
}
</style>
