/**
 * 路由配置
 */
import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/store/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/login/LoginPage.vue'),
    meta: { title: '登录', noAuth: true },
  },
  {
    path: '/',
    component: () => import('@/layout/MainLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/DashboardPage.vue'),
        meta: { title: '数据看板' },
      },
      {
        path: 'images',
        name: 'Images',
        component: () => import('@/views/image/ImagePage.vue'),
        meta: { title: '图像管理' },
      },
      {
        path: 'detection/:id',
        name: 'Detection',
        component: () => import('@/views/detection/DetectionPage.vue'),
        meta: { title: '检测结果' },
      },
      {
        path: 'fields',
        name: 'Fields',
        component: () => import('@/views/field/FieldPage.vue'),
        meta: { title: '田间管理' },
      },
      {
        path: 'models',
        name: 'Models',
        component: () => import('@/views/model/ModelPage.vue'),
        meta: { title: '模型管理' },
      },
      {
        path: 'weed-species',
        name: 'WeedSpecies',
        component: () => import('@/views/weed/WeedPage.vue'),
        meta: { title: '杂草知识库' },
      },
      {
        path: 'alerts',
        name: 'Alerts',
        component: () => import('@/views/alert/AlertPage.vue'),
        meta: { title: '预警中心' },
      },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// 路由守卫
router.beforeEach((to, from, next) => {
  document.title = `${to.meta.title || '首页'} - 棉花田杂草识别系统`
  const userStore = useUserStore()
  if (!to.meta.noAuth && !userStore.isLoggedIn) {
    next('/login')
  } else {
    next()
  }
})

export default router
