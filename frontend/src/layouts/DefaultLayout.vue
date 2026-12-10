<template>
  <div class="relative h-screen overflow-hidden md:flex">
    <!-- Mobile Menu Header -->
    <div class="bg-hc-gradient-sidebar text-white flex justify-between items-center md:hidden shrink-0 border-b border-[#9EB1C9]/20">
      <router-link to="/" class="flex items-center gap-2.5 px-4 py-3 text-white font-bold">
        <span class="inline-flex h-8 w-8 items-center justify-center rounded-lg bg-hc-gradient-brand ring-1 ring-white/30 shadow-xs">
          <CubeTransparentIcon class="h-5 w-5 text-white" />
        </span>
        <span class="tracking-tight">{{ SYSTEM_TITLE }}</span>
      </router-link>
      <button
        type="button"
        @click="sidebarOpen = !sidebarOpen"
        class="p-4 text-white/90 hover:text-white hover:bg-white/10 transition-colors duration-[150ms] ease-[var(--ease-smooth-out)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#9EB1C9]"
        aria-label="Abrir menu lateral"
      >
        <Bars3Icon class="h-6 w-6" />
      </button>
    </div>

    <!-- Mobile Backdrop -->
    <Transition name="hc-backdrop">
      <div
        v-if="sidebarOpen"
        class="fixed inset-0 bg-[#465870]/45 backdrop-blur-[2px] z-10 md:hidden"
        @click="sidebarOpen = false"
        aria-hidden="true"
      ></div>
    </Transition>

    <!-- Sidebar (Expansível / Recolhível) -->
    <aside
      :class="[
        sidebarOpen ? 'translate-x-0' : '-translate-x-full',
        isCollapsed ? 'md:w-20' : 'md:w-64'
      ]"
      class="bg-hc-gradient-sidebar border-r border-[#465870]/20 text-white/90 pt-7 pb-2 px-2 absolute inset-y-0 left-0 transform md:relative md:translate-x-0 transition-[width,transform] duration-[250ms] ease-[var(--ease-smooth-out)] z-20 h-full shrink-0 flex flex-col justify-between overflow-y-auto"
    >
      <div>
        <!-- Clique no nome do sistema recolhe/expande a barra lateral -->
        <div
          @click="toggleSidebar"
          title="Clique para recolher / expandir o menu"
          :class="isCollapsed ? 'justify-center px-1' : 'px-3'"
          class="cursor-pointer text-white flex items-center space-x-3 mb-6 hover:opacity-95 transition-opacity duration-[150ms] ease-[var(--ease-smooth-out)] group"
        >
          <span class="inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-xl bg-hc-gradient-brand ring-1 ring-white/30 shadow-sm transition-transform duration-[150ms] ease-[var(--ease-smooth-out)] group-hover:scale-105">
            <CubeTransparentIcon class="h-5 w-5 text-white" />
          </span>
          <span v-if="!isCollapsed" class="text-xl font-extrabold leading-snug tracking-tight break-words select-none">
            {{ SYSTEM_TITLE }}
          </span>
        </div>

        <div class="px-3 my-4">
          <div class="border-t border-[#9EB1C9]/20"></div>
        </div>

        <!-- Links de Navegação -->
        <nav class="space-y-1.5">
          <router-link
            to="/"
            :title="isCollapsed ? 'Início' : ''"
            :class="[isCollapsed ? 'justify-center px-2' : 'px-4']"
            class="flex items-center space-x-3 py-2.5 rounded-lg transition-[background-color,color] duration-[150ms] ease-[var(--ease-smooth-out)] hover:bg-white/10 hover:text-white"
          >
            <HomeIcon class="h-6 w-6 shrink-0" />
            <span v-if="!isCollapsed" class="truncate">Início</span>
          </router-link>

          <template v-if="authStore.isAuthenticated">
            <router-link
              to="/fila"
              :title="isCollapsed ? `Fila de Exames${vencidos24h > 0 ? ` (${vencidos24h} vencidos)` : ''}` : ''"
              :class="[isCollapsed ? 'justify-center px-2 relative' : 'px-4 justify-between']"
              class="flex items-center py-2.5 rounded-lg transition-[background-color,color] duration-[150ms] ease-[var(--ease-smooth-out)] hover:bg-white/10 hover:text-white"
            >
              <span class="flex items-center space-x-3 min-w-0">
                <QueueListIcon class="h-6 w-6 shrink-0" />
                <span v-if="!isCollapsed" class="truncate">Fila de Exames</span>
              </span>
              <span
                v-if="vencidos24h > 0 && !isCollapsed"
                class="ml-2 inline-flex items-center justify-center rounded-full bg-red-600/90 px-2 py-0.5 text-[11px] font-bold text-white tabular-nums shrink-0"
                title="Prazos de confirmação 24h vencidos"
              >
                {{ vencidos24h }}
              </span>
              <span
                v-else-if="vencidos24h > 0 && isCollapsed"
                class="absolute top-2 right-2 h-2 w-2 rounded-full bg-red-500"
                aria-hidden="true"
              ></span>
            </router-link>

            <router-link
              to="/importacao"
              :title="isCollapsed ? 'Importação Forms' : ''"
              :class="[isCollapsed ? 'justify-center px-2' : 'px-4']"
              class="flex items-center space-x-3 py-2.5 rounded-lg transition-[background-color,color] duration-[150ms] ease-[var(--ease-smooth-out)] hover:bg-white/10 hover:text-white"
            >
              <ArrowUpTrayIcon class="h-6 w-6 shrink-0" />
              <span v-if="!isCollapsed" class="truncate">Importação Forms</span>
            </router-link>

            <router-link
              to="/regras"
              :title="isCollapsed ? 'Regras de Triagem' : ''"
              :class="[isCollapsed ? 'justify-center px-2' : 'px-4']"
              class="flex items-center space-x-3 py-2.5 rounded-lg transition-[background-color,color] duration-[150ms] ease-[var(--ease-smooth-out)] hover:bg-white/10 hover:text-white"
            >
              <AdjustmentsHorizontalIcon class="h-6 w-6 shrink-0" />
              <span v-if="!isCollapsed" class="truncate">Regras de Triagem</span>
            </router-link>

            <router-link
              to="/dashboard"
              :title="isCollapsed ? 'Dashboard KPIs' : ''"
              :class="[isCollapsed ? 'justify-center px-2' : 'px-4']"
              class="flex items-center space-x-3 py-2.5 rounded-lg transition-[background-color,color] duration-[150ms] ease-[var(--ease-smooth-out)] hover:bg-white/10 hover:text-white"
            >
              <ChartBarIcon class="h-6 w-6 shrink-0" />
              <span v-if="!isCollapsed" class="truncate">Dashboard KPIs</span>
            </router-link>

            <div class="px-2 py-1.5">
              <div class="border-t border-[#9EB1C9]/20"></div>
            </div>

            <router-link
              to="/configuracoes"
              :title="isCollapsed ? 'Configurações' : ''"
              :class="[isCollapsed ? 'justify-center px-2' : 'px-4']"
              class="flex items-center space-x-3 py-2.5 rounded-lg transition-[background-color,color] duration-[150ms] ease-[var(--ease-smooth-out)] hover:bg-white/10 hover:text-white"
            >
              <Cog6ToothIcon class="h-6 w-6 shrink-0" />
              <span v-if="!isCollapsed" class="truncate">Configurações</span>
            </router-link>
          </template>

        </nav>
      </div>

      <!-- Rodapé de Versão da Sidebar -->
      <div
        v-if="!isCollapsed"
        class="px-4 pt-3 pb-1 border-t border-[#9EB1C9]/20 text-xs text-[#9EB1C9] mt-auto truncate transition-opacity duration-[150ms]"
      >
        <p class="font-semibold text-white truncate">{{ APP_NAME }}</p>
        <p class="text-[11px] text-[#9EB1C9]/90 truncate">Central de Marcação · v{{ APP_VERSION }} | HC-UFPE</p>
      </div>
      <div
        v-else
        class="px-2 pt-3 pb-1 border-t border-[#9EB1C9]/20 text-[10px] text-center text-[#9EB1C9] mt-auto"
      >
        v{{ APP_VERSION }}
      </div>
    </aside>

    <!-- Content -->
    <div class="flex-1 flex flex-col bg-paper-bg overflow-y-auto h-full">
      <header class="flex justify-between items-center px-6 py-4 bg-white/90 backdrop-blur-md border-b border-[#9EB1C9]/35 sticky top-0 z-10">
        <div>
          <h1 class="text-2xl font-semibold text-paper-text tracking-tight">{{ $route.name }}</h1>
        </div>
        <div>
          <router-link v-if="!authStore.isAuthenticated" to="/login">
            <Button variant="primary">
              <template #icon>
                <ArrowRightOnRectangleIcon class="h-5 w-5" />
              </template>
              Login
            </Button>
          </router-link>
          <ProfileDropdown v-else />
        </div>
      </header>
      <main class="flex-1">
        <div class="container py-4 md:py-6">
          <router-view v-slot="{ Component, route: currentRoute }">
            <Transition name="hc-page" mode="out-in">
              <component :is="Component" :key="currentRoute.path" />
            </Transition>
          </router-view>
        </div>
      </main>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { useRoute } from 'vue-router';
import {
  HomeIcon,
  Cog6ToothIcon,
  CubeTransparentIcon,
  Bars3Icon,
  ArrowRightOnRectangleIcon,
  QueueListIcon,
  ArrowUpTrayIcon,
  AdjustmentsHorizontalIcon,
  ChartBarIcon,
} from '@heroicons/vue/24/outline';
import ProfileDropdown from '../components/ProfileDropdown.vue';
import Button from '../components/Button.vue';
import { useAuthStore } from '../stores/auth';
import { useDashboardStore } from '../stores/dashboard';
import { useExamesStore } from '../stores/exames';
import { APP_VERSION, APP_NAME, SYSTEM_TITLE } from '../config/version';

const sidebarOpen = ref(false);
const isCollapsed = ref(false);

const route = useRoute();
const authStore = useAuthStore();
const examesStore = useExamesStore();

const vencidos24h = computed(() => examesStore.vencidos24h ?? 0);

const toggleSidebar = () => {
  isCollapsed.value = !isCollapsed.value;
};

watch(
  () => [authStore.isAuthenticated, route.path] as const,
  ([autenticado, caminho]) => {
    if (!autenticado) {
      examesStore.limparVencidos24h();
      return;
    }
    void examesStore.atualizarVencidos24h();
    if (caminho === '/dashboard') void useDashboardStore().atualizarIndicadores();
  },
  { immediate: true },
);

// Close mobile sidebar on route change
watch(
  () => route.path,
  () => {
    sidebarOpen.value = false;
  },
);
</script>
