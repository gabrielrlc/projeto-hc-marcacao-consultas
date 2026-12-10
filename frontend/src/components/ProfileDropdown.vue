<template>
  <div class="relative">
    <button
      type="button"
      @click="isOpen = !isOpen"
      aria-label="Abrir perfil do usuário"
      class="relative z-10 block h-10 w-10 rounded-full overflow-hidden border-2 border-[#7389A6] hover:border-[#465870] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#9EB1C9] focus-visible:ring-offset-2 transition-[border-color,transform] duration-[150ms] ease-[var(--ease-smooth-out)] active:scale-95 cursor-pointer"
    >
      <UserCircleIcon class="h-full w-full text-[#5A6F8C]" />
    </button>

    <div v-if="isOpen" @click="isOpen = false" class="fixed inset-0 h-full w-full z-10"></div>

    <Transition name="hc-dropdown">
      <div
        v-if="isOpen"
        class="absolute right-0 mt-2 w-80 bg-white rounded-xl shadow-2xl z-20 border border-[#9EB1C9]/35 overflow-hidden origin-top-right"
      >
        <div class="p-5">
          <div class="flex items-center space-x-4">
            <div class="flex-shrink-0">
              <div class="h-14 w-14 rounded-full bg-[#9EB1C9]/15 flex items-center justify-center border border-[#9EB1C9]/40">
                <UserCircleIcon class="h-10 w-10 text-[#5A6F8C]" />
              </div>
            </div>
            <div class="flex-1 min-w-0">
              <p class="text-lg font-bold text-[#465870] leading-tight break-words">
                {{ authStore.user?.givenName?.[0] || authStore.user?.username || 'Usuário' }}
              </p>
              <p class="text-sm text-[#5A6F8C] break-all mt-0.5">
                {{ authStore.user?.userPrincipalName?.[0] || authStore.user?.username }}
              </p>
            </div>
          </div>
        </div>

        <div class="border-t border-[#9EB1C9]/25 bg-[#9EB1C9]/8">
          <div class="p-5 space-y-4 text-sm">
            <div class="flex items-start">
              <BriefcaseIcon class="h-5 w-5 mr-3 text-[#7389A6] shrink-0 mt-0.5" />
              <div class="flex-1">
                <p class="text-[10px] font-bold text-[#5A6F8C] uppercase tracking-wider mb-0.5">Cargo</p>
                <p class="text-slate-800 font-medium leading-snug">{{ authStore.user?.title?.[0] || 'Não Informado' }}</p>
              </div>
            </div>
            <div class="flex items-start">
              <BuildingOffice2Icon class="h-5 w-5 mr-3 text-[#7389A6] shrink-0 mt-0.5" />
              <div class="flex-1">
                <p class="text-[10px] font-bold text-[#5A6F8C] uppercase tracking-wider mb-0.5">Setor</p>
                <p class="text-slate-800 font-medium leading-snug">{{ authStore.user?.department?.[0] || 'Não Informado' }}</p>
              </div>
            </div>
            <div class="flex items-start">
              <IdentificationIcon class="h-5 w-5 mr-3 text-[#7389A6] shrink-0 mt-0.5" />
              <div class="flex-1">
                <p class="text-[10px] font-bold text-[#5A6F8C] uppercase tracking-wider mb-0.5">Matrícula</p>
                <p class="text-slate-800 font-medium leading-snug">{{ authStore.user?.employeeNumber?.[0] || 'Não Informado' }}</p>
              </div>
            </div>
          </div>
        </div>

        <div class="border-t border-[#9EB1C9]/25 bg-white">
          <a
            href="#"
            @click.prevent="handleLogout"
            class="flex items-center justify-center px-4 py-3.5 text-sm font-semibold text-red-600 hover:bg-red-50 hover:text-red-700 transition-colors duration-[150ms] ease-[var(--ease-smooth-out)]"
          >
            <ArrowLeftOnRectangleIcon class="h-5 w-5 mr-2" />
            <span>Sair da Conta</span>
          </a>
        </div>
      </div>
    </Transition>
  </div>
</template>

<script setup lang="ts">
import { ref, watch } from 'vue';
import { useRoute, useRouter } from 'vue-router';
import { UserCircleIcon, ArrowLeftOnRectangleIcon, BriefcaseIcon, BuildingOffice2Icon, IdentificationIcon } from '@heroicons/vue/24/outline';
import { useAuthStore } from '../stores/auth';

const route = useRoute();
const router = useRouter();
const authStore = useAuthStore();
const isOpen = ref(false);

const handleLogout = async () => {
  await authStore.logout(router);
};

// Close dropdown on navigation
watch(() => route.path, () => {
  isOpen.value = false;
});
</script>
