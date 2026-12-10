<template>
  <Transition name="hc-backdrop">
    <div v-if="isLoading" class="fixed inset-0 bg-[#465870]/45 backdrop-blur-[2px] z-50 flex items-center justify-center">
      <div class="animate-spin rounded-full h-14 w-14 border-4 border-[#9EB1C9]/45 border-t-white"></div>
    </div>
  </Transition>
</template>

<script setup lang="ts">
import { useUiStore } from '../stores/ui';
import { storeToRefs } from 'pinia';

const uiStore = useUiStore();
const { isLoading } = storeToRefs(uiStore);
</script>
