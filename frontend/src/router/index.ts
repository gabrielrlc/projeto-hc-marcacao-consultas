import { createRouter, createWebHistory, NavigationGuardNext } from 'vue-router';
import { useAuthStore } from '../stores/auth';

const routes = [
  {
    path: '/',
    name: 'Início',
    component: () => import('../views/Home.vue'),
  },
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/Login.vue'),
    meta: { layout: 'LoginLayout' },
  },
  {
    path: '/fila',
    name: 'Fila de Exames',
    component: () => import('../views/FilaExames.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/importacao',
    name: 'Importação Forms',
    component: () => import('../views/ImportacaoForms.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/regras',
    name: 'Regras de Triagem',
    component: () => import('../views/RegrasConfiguracao.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/dashboard',
    name: 'Dashboard de KPIs',
    component: () => import('../views/DashboardKpis.vue'),
    meta: { requiresAuth: true },
  },
  {
    path: '/configuracoes',
    name: 'Configuracoes',
    component: () => import('../views/Configuracoes.vue'),
    meta: { requiresAuth: true },
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
  linkActiveClass: 'hc-nav-active',
  linkExactActiveClass: 'hc-nav-active',
});

router.beforeEach((to, _from, next: NavigationGuardNext) => {
  // Pinia store must be used inside a function to ensure it's initialized
  const authStore = useAuthStore();

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    next({ name: 'Login' });
  } else {
    next();
  }
});

router.afterEach((to) => {
  document.title = to.name ? `${String(to.name)} | Fila HC` : 'Fila HC | HC-UFPE';
});

export default router;
