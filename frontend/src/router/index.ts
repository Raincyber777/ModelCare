import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'
import DefaultLayout from '@/layouts/DefaultLayout.vue'
import { useSessionStore } from '@/stores/session'

const routes: RouteRecordRaw[] = [
  {
    path: '/login',
    name: 'login',
    component: () => import('@/views/LoginView.vue'),
    meta: { title: '登录', public: true },
  },
  {
    path: '/',
    component: DefaultLayout,
    redirect: '/overview',
    children: [
      {
        path: 'overview',
        name: 'overview',
        component: () => import('@/views/OverviewView.vue'),
        meta: { title: '系统总览', group: '工作台' },
      },
      {
        path: 'monitor',
        name: 'monitor',
        component: () => import('@/views/LiveMonitorView.vue'),
        meta: { title: '实时监控', group: '实时监测' },
      },
      {
        path: 'recognition',
        name: 'recognition',
        component: () => import('@/views/RecognitionView.vue'),
        meta: { title: '护理行为识别', group: '实时监测' },
      },
      {
        path: 'audio',
        name: 'audio',
        component: () => import('@/views/AudioEventsView.vue'),
        meta: { title: '音频事件', group: '实时监测' },
      },
      {
        path: 'devices/video',
        name: 'video-devices',
        component: () => import('@/views/VideoDevicesView.vue'),
        meta: { title: '视频设备', group: '设备与模型' },
      },
      {
        path: 'devices/edge',
        name: 'edge-devices',
        component: () => import('@/views/EdgeDevicesView.vue'),
        meta: { title: '边缘设备', group: '设备与模型' },
      },
      {
        path: 'models',
        name: 'models',
        component: () => import('@/views/ModelsView.vue'),
        meta: { title: '模型管理', group: '设备与模型' },
      },
      {
        path: 'records',
        name: 'records',
        component: () => import('@/views/RecordsView.vue'),
        meta: { title: '识别记录', group: '数据管理' },
      },
      {
        path: 'cache',
        name: 'cache',
        component: () => import('@/views/CacheSyncView.vue'),
        meta: { title: '数据缓存与续传', group: '数据管理' },
      },
      {
        path: 'settings',
        name: 'settings',
        component: () => import('@/views/SettingsView.vue'),
        meta: { title: '系统设置', group: '系统管理' },
      },
    ],
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/overview',
  },
]

export const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 }),
})

router.beforeEach((to) => {
  const session = useSessionStore()
  session.restore()
  if (!to.meta.public && !session.isAuthenticated) {
    return { name: 'login', query: { redirect: to.fullPath } }
  }
  if (to.name === 'login' && session.isAuthenticated) {
    return { name: 'overview' }
  }
  return true
})

router.afterEach((to) => {
  const title = (to.meta.title as string) || ''
  document.title = title ? `${title} · 护程` : '护程 · CARE PROCESS MONITORING'
})
