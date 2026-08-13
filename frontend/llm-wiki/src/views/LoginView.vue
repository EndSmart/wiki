<template>
  <div class="auth-page">
    <div class="auth-card">
      <div class="auth-header">
        <h1>LLM Wiki</h1>
        <p>{{ isLogin ? '登录到您的账户' : '创建新账户' }}</p>
      </div>

      <form @submit.prevent="handleSubmit" class="auth-form">
        <div class="form-group">
          <label>用户名</label>
          <input 
            v-model="form.username" 
            type="text" 
            placeholder="请输入用户名"
            required
          />
        </div>

        <div class="form-group" v-if="!isLogin">
          <label>邮箱</label>
          <input 
            v-model="form.email" 
            type="email" 
            placeholder="请输入邮箱（可选）"
          />
        </div>

        <div class="form-group">
          <label>密码</label>
          <input 
            v-model="form.password" 
            type="password" 
            placeholder="请输入密码"
            required
          />
        </div>

        <div class="form-group" v-if="!isLogin">
          <label>确认密码</label>
          <input 
            v-model="form.confirmPassword" 
            type="password" 
            placeholder="请再次输入密码"
            required
          />
        </div>

        <div class="error-message" v-if="error">{{ error }}</div>

        <button type="submit" class="btn-primary" :disabled="authStore.loading">
          {{ authStore.loading ? '处理中...' : (isLogin ? '登录' : '注册') }}
        </button>
      </form>

      <div class="auth-switch">
        <span>{{ isLogin ? '还没有账户？' : '已有账户？' }}</span>
        <button class="btn-link" @click="isLogin = !isLogin">
          {{ isLogin ? '立即注册' : '立即登录' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../stores/auth'

const router = useRouter()
const authStore = useAuthStore()

const isLogin = ref(true)
const error = ref('')
const form = ref({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
})

async function handleSubmit() {
  error.value = ''
  
  if (!isLogin.value && form.value.password !== form.value.confirmPassword) {
    error.value = '两次输入的密码不一致'
    return
  }
  
  try {
    if (isLogin.value) {
      const success = await authStore.login({
        username: form.value.username,
        password: form.value.password,
      })
      if (success) {
        router.push('/')
      } else {
        error.value = '登录失败，请检查用户名和密码'
      }
    } else {
      const success = await authStore.register({
        username: form.value.username,
        email: form.value.email || undefined,
        password: form.value.password,
      })
      if (success) {
        // 注册成功后自动登录
        const loginSuccess = await authStore.login({
          username: form.value.username,
          password: form.value.password,
        })
        if (loginSuccess) {
          router.push('/')
        }
      } else {
        error.value = '注册失败'
      }
    }
  } catch (e: any) {
    error.value = e.response?.data?.detail || '操作失败，请重试'
  }
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
}

.auth-card {
  background: white;
  padding: 40px;
  border-radius: 16px;
  width: 400px;
  max-width: 90%;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.auth-header {
  text-align: center;
  margin-bottom: 32px;
}

.auth-header h1 {
  color: #1a1a2e;
  font-size: 28px;
  margin-bottom: 8px;
}

.auth-header p {
  color: #666;
}

.auth-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-group label {
  font-size: 14px;
  color: #333;
  font-weight: 500;
}

.form-group input {
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 14px;
  transition: all 0.3s;
}

.form-group input:focus {
  outline: none;
  border-color: #e94560;
}

.error-message {
  color: #e94560;
  font-size: 14px;
  text-align: center;
}

.btn-primary {
  padding: 14px;
  background: #e94560;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 16px;
  font-weight: 500;
  transition: all 0.3s;
}

.btn-primary:hover {
  background: #d63850;
}

.btn-primary:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.auth-switch {
  margin-top: 24px;
  text-align: center;
  font-size: 14px;
  color: #666;
}

.btn-link {
  background: none;
  border: none;
  color: #e94560;
  cursor: pointer;
  font-size: 14px;
  margin-left: 4px;
}

.btn-link:hover {
  text-decoration: underline;
}
</style>
