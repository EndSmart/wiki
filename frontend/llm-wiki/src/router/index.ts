import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../stores/auth'
import HomeView from '../views/HomeView.vue'
import LoginView from '../views/LoginView.vue'
import SessionsView from '../views/SessionsView.vue'
import SessionDetail from '../views/SessionDetail.vue'
import DocumentsView from '../views/DocumentsView.vue'
import DocumentEditor from '../views/DocumentEditor.vue'
import AssembleView from '../views/AssembleView.vue'
import ImportView from '../views/ImportView.vue'
import SearchView from '../views/SearchView.vue'

import TagsView from '../views/TagsView.vue'
import GraphView from '../views/GraphView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/login', name: 'login', component: LoginView, meta: { public: true } },
    { path: '/', name: 'home', component: HomeView },
    { path: '/sessions', name: 'sessions', component: SessionsView },
    { path: '/sessions/:id', name: 'session-detail', component: SessionDetail },
    { path: '/documents', name: 'documents', component: DocumentsView },
    { path: '/documents/:id', name: 'document-editor', component: DocumentEditor },
    { path: '/assemble', name: 'assemble', component: AssembleView },
    { path: '/import', name: 'import', component: ImportView },
    { path: '/search', name: 'search', component: SearchView },
    { path: '/tags', name: 'tags', component: TagsView },
    { path: '/graph', name: 'graph', component: GraphView },
  ],
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  
  if (to.meta.public) {
    // 公开页面
    if (authStore.isLoggedIn && to.path === '/login') {
      next('/')
    } else {
      next()
    }
  } else {
    // 需要登录
    if (authStore.isLoggedIn) {
      next()
    } else {
      next('/login')
    }
  }
})

export default router
