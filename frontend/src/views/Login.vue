<template>
  <div class="w-full max-w-md t-stagger-item">
    <Card class="!border-white/40 !rounded-2xl !shadow-[0_20px_50px_rgba(40,52,68,0.32)]">
      <template #header>
        <div class="flex flex-col items-center text-center gap-2 py-1">
          <span class="inline-flex h-12 w-12 items-center justify-center rounded-xl bg-hc-gradient-brand ring-1 ring-white/40 shadow-md">
            <CubeTransparentIcon class="h-7 w-7 text-white" />
          </span>
          <div>
            <h1 class="text-2xl font-extrabold tracking-tight text-[#465870]">{{ SYSTEM_TITLE }}</h1>
            <p class="text-xs font-medium text-[#5A6F8C] mt-0.5">Central de Marcação · HC-UFPE</p>
          </div>
        </div>
      </template>
      <form @submit.prevent="handleLogin">
        <div class="mb-4">
          <label class="block text-sm font-bold text-[#465870] mb-1.5" for="username">
            Usuário
          </label>
          <input v-model="username" class="form-control" id="username" type="text" placeholder="Ex.: EBSERHNET\\usuario">
        </div>
        <div class="mb-5">
          <label class="block text-sm font-bold text-[#465870] mb-1.5" for="password">
            Senha
          </label>
          <div class="relative">
            <input v-model="password" class="form-control pr-10" id="password" :type="passwordFieldType" placeholder="******************">
            <button
              type="button"
              @click="togglePasswordVisibility"
              aria-label="Alternar visibilidade da senha"
              class="absolute inset-y-0 right-0 px-3 flex items-center text-[#5A6F8C] hover:text-[#465870] transition-colors duration-[150ms] cursor-pointer"
            >
              <component :is="passwordFieldType === 'password' ? EyeIcon : EyeSlashIcon" class="h-5 w-5" />
            </button>
          </div>
        </div>
        <div class="mb-6">
          <label class="inline-flex items-center cursor-pointer select-none">
            <input type="checkbox" v-model="rememberMe" class="h-4 w-4 rounded border-[#9EB1C9] accent-[#5A6F8C] text-[#5A6F8C] focus:ring-[#9EB1C9]">
            <span class="ml-2 text-sm text-slate-700">Lembrar de mim</span>
          </label>
        </div>
        <div class="flex items-center justify-center space-x-3">
          <Button type="button" variant="secondary" @click="clearForm" class="w-1/2">
            <template #icon>
              <XCircleIcon class="h-5 w-5" />
            </template>
            Limpar
          </Button>
          <Button type="submit" variant="primary" :disabled="loading" class="w-1/2">
            <template #icon>
              <ArrowRightOnRectangleIcon class="h-5 w-5" />
            </template>
            Entrar
          </Button>
        </div>
      </form>
    </Card>
    <div v-if="error" class="mt-4 bg-red-50 border border-red-300 text-red-800 px-4 py-3 rounded-xl shadow-sm relative t-shake" role="alert">
      <strong class="font-bold">Erro: </strong>
      <span class="block sm:inline">{{ error }}</span>
    </div>

    <!-- Rodapé de Versão -->
    <div class="mt-6 text-center text-xs text-white/85 space-y-1">
      <p class="font-semibold text-white">{{ HOSPITAL_NAME }}</p>
      <p class="text-white/80">{{ DEPARTMENT_NAME }} | Versão {{ APP_VERSION }}</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '../stores/auth';
import Card from '../components/Card.vue';
import Button from '../components/Button.vue';
import { ArrowRightOnRectangleIcon, CubeTransparentIcon, EyeIcon, EyeSlashIcon, XCircleIcon } from '@heroicons/vue/24/outline';
import { APP_VERSION, HOSPITAL_NAME, DEPARTMENT_NAME, SYSTEM_TITLE } from '../config/version';

const username = ref('');
const password = ref('');
const rememberMe = ref(false);
const error = ref('');
const loading = ref(false);
const passwordVisible = ref(false);

const router = useRouter();
const authStore = useAuthStore();

const passwordFieldType = computed(() => passwordVisible.value ? 'text' : 'password');

const togglePasswordVisibility = () => {
  passwordVisible.value = !passwordVisible.value;
};

const clearForm = () => {
  username.value = '';
  password.value = '';
  rememberMe.value = false;
  error.value = '';
};

const handleLogin = async () => {
  loading.value = true;
  error.value = '';
  try {
    await authStore.login(username.value, password.value, rememberMe.value);
    await router.push('/');
  } catch (e: any) {
    error.value = e.response?.data?.detail || e.message || 'An unknown error occurred';
  } finally {
    loading.value = false;
  }
};
</script>
