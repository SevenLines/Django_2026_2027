import LoginPage from '@/pages/LoginPage.vue'
import MainPage from '@/pages/MainPage.vue'
import MarkupPage from '@/pages/MarkupPage.vue'
import StudentsPage from '@/pages/StudentsPage.vue'
import { createRouter, createWebHistory } from 'vue-router'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  linkActiveClass: 'active',
  linkExactActiveClass: 'active-exact',
  routes: [
    {
      path: "/",
      component: MainPage
    },
    {
      path: "/login",
      component: LoginPage
    },
    {
      path: "/students",
      component: StudentsPage
    },
    {
      path: "/markup",
      component: MarkupPage
    }
  ],
})

export default router
