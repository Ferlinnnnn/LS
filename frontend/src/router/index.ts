import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/Login.vue'
import HomeView from '../views/Home.vue'

import ReadersView from '../views/Readers.vue'
import PublishersView from '../views/Publishers.vue'
import BooksView from '../views/Books.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'login',
      component: LoginView
    },
    {
      path: '/home',
      name: 'home',
      component: HomeView
    },
    {
      path: '/readers',
      name: 'readers',
      component: ReadersView
    },
    {
      path: '/publishers',
      name: 'publishers',
      component: PublishersView
    },
    {
      path: '/books',
      name: 'books',
      component: BooksView
    },
    {
      path: '/collections',
      name: 'Collections',
      component: () => import('../views/Collections.vue')
    },
    {
      path: '/borrow',
      name: 'Borrowing',
      component: () => import('../views/Borrowing.vue')
    },
    {
      path: '/fines',
      name: 'Fines',
      component: () => import('../views/Fines.vue')
    },
    {
      path: '/about',
      name: 'about',
      // route level code-splitting
      // this generates a separate chunk (About.[hash].js) for this route
      // which is lazy-loaded when the route is visited.
      component: () => import('../views/AboutView.vue')
    }
  ]
})

export default router
