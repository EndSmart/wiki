<template>
  <div class="tags">
    <header class="page-header">
      <h2>标签管理</h2>
      <button class="btn-primary" @click="showCreateModal = true">
        + 新建标签
      </button>
    </header>

    <div class="tag-grid" v-if="tagStore.tags.length > 0">
      <div 
        v-for="tag in tagStore.tags" 
        :key="tag.id"
        class="tag-card"
        :style="{ borderColor: tag.color }"
      >
        <div class="tag-header">
          <span class="tag-dot" :style="{ background: tag.color }"></span>
          <h3>{{ tag.name }}</h3>
        </div>
        <div class="tag-actions">
          <button class="btn-icon" @click="editTag(tag)">✏️</button>
          <button class="btn-icon" @click="handleDelete(tag.id)">🗑️</button>
        </div>
      </div>
    </div>

    <div class="empty" v-else>
      <p>暂无标签，点击上方按钮创建</p>
    </div>

    <!-- 创建/编辑 Modal -->
    <div class="modal" v-if="showCreateModal || showEditModal">
      <div class="modal-content">
        <h3>{{ showEditModal ? '编辑标签' : '新建标签' }}</h3>
        <input 
          v-model="tagForm.name" 
          placeholder="标签名称"
          class="input"
        />
        <div class="color-picker">
          <label>选择颜色</label>
          <div class="color-options">
            <button 
              v-for="color in presetColors" 
              :key="color"
              class="color-btn"
              :class="{ active: tagForm.color === color }"
              :style="{ background: color }"
              @click="tagForm.color = color"
            ></button>
          </div>
        </div>
        <input 
          v-model="tagForm.color" 
          placeholder="自定义颜色 (#3b82f6)"
          class="input"
        />
        <div class="modal-actions">
          <button class="btn-secondary" @click="closeModal">取消</button>
          <button class="btn-primary" @click="handleSave">
            {{ showEditModal ? '保存' : '创建' }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useTagStore } from '../stores/tag'
import type { TagResponse, TagCreate } from '../types'

const tagStore = useTagStore()
const showCreateModal = ref(false)
const showEditModal = ref(false)
const editingTagId = ref<number | null>(null)

const presetColors = [
  '#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6',
  '#ec4899', '#06b6d4', '#84cc16', '#f97316', '#6366f1',
]

const tagForm = ref<TagCreate>({
  name: '',
  color: '#3b82f6',
})

function resetForm() {
  tagForm.value = { name: '', color: '#3b82f6' }
  editingTagId.value = null
}

function closeModal() {
  showCreateModal.value = false
  showEditModal.value = false
  resetForm()
}

function editTag(tag: TagResponse) {
  editingTagId.value = tag.id
  tagForm.value = { name: tag.name, color: tag.color }
  showEditModal.value = true
}

async function handleSave() {
  if (!tagForm.value.name.trim()) return
  
  if (showEditModal.value && editingTagId.value) {
    await tagStore.updateTag(editingTagId.value, tagForm.value)
  } else {
    await tagStore.createTag(tagForm.value)
  }
  closeModal()
}

async function handleDelete(id: number) {
  if (confirm('确定要删除这个标签吗？关联的文档将不再显示此标签。')) {
    await tagStore.deleteTag(id)
  }
}

onMounted(() => {
  tagStore.fetchTags()
})
</script>

<style scoped>
.tags {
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

.tag-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 16px;
}

.tag-card {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: white;
  padding: 20px;
  border-radius: 12px;
  border-left: 4px solid;
  box-shadow: 0 2px 4px rgba(0,0,0,0.05);
  transition: all 0.3s;
}

.tag-card:hover {
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
  transform: translateY(-2px);
}

.tag-header {
  display: flex;
  align-items: center;
  gap: 12px;
}

.tag-dot {
  width: 14px;
  height: 14px;
  border-radius: 50%;
}

.tag-header h3 {
  color: #1a1a2e;
  font-size: 16px;
}

.tag-actions {
  display: flex;
  gap: 8px;
}

.btn-icon {
  background: none;
  border: none;
  cursor: pointer;
  font-size: 16px;
  padding: 6px;
  border-radius: 6px;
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
  width: 400px;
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

.color-picker {
  margin-bottom: 16px;
}

.color-picker label {
  display: block;
  font-size: 14px;
  color: #666;
  margin-bottom: 10px;
}

.color-options {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.color-btn {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  border: 3px solid transparent;
  cursor: pointer;
  transition: all 0.3s;
}

.color-btn.active {
  border-color: #1a1a2e;
  transform: scale(1.1);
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
