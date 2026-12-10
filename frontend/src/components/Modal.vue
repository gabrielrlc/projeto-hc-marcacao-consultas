<template>
  <teleport to="body">
    <!-- Overlay com Blur -->
    <transition name="fade">
      <div
        v-if="show"
        class="fixed inset-0 bg-[#465870]/50 backdrop-blur-[2px] z-40"
        @click="close"
      ></div>
    </transition>

    <!-- Container do Modal -->
    <transition name="modal-scale">
      <div
        v-if="show"
        class="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6"
      >
        <div
          :class="largura"
          class="bg-white rounded-2xl border border-[#9EB1C9]/30 shadow-2xl w-full overflow-hidden"
          @click.stop
        >
          <!-- Header -->
          <div class="px-6 py-4 border-b border-[#9EB1C9]/25 flex justify-between items-center bg-[#9EB1C9]/8">
            <h2 class="text-xl font-bold text-[#465870]">
              <slot name="header">Título do Modal</slot>
            </h2>
            <button
              type="button"
              @click="close"
              aria-label="Fechar modal"
              class="p-2 rounded-full text-[#5A6F8C] hover:text-[#465870] hover:bg-[#9EB1C9]/20 transition-colors duration-[150ms] ease-[var(--ease-smooth-out)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#9EB1C9] cursor-pointer"
            >
              <XMarkIcon class="h-6 w-6" />
            </button>
          </div>

          <!-- Body -->
          <div class="px-6 py-6 text-slate-700 leading-relaxed">
            <slot></slot>
          </div>

          <!-- Footer -->
          <div v-if="$slots.footer" class="px-6 py-4 border-t border-[#9EB1C9]/25 bg-[#9EB1C9]/8 flex justify-end space-x-3">
            <slot name="footer"></slot>
          </div>
        </div>
      </div>
    </transition>
  </teleport>
</template>

<script setup lang="ts">
import { onMounted, onUnmounted, watch } from 'vue';
import { XMarkIcon } from '@heroicons/vue/24/outline';

const props = defineProps({
  show: { type: Boolean, default: false },
  // Classe Tailwind de largura máxima; telas existentes continuam com max-w-lg.
  largura: { type: String, default: 'max-w-lg' },
});

const emit = defineEmits(['close']);
const close = () => emit('close');

// Bloqueia o scroll do corpo quando o modal abre
watch(() => props.show, (newVal) => {
  if (newVal) {
    document.body.style.overflow = 'hidden';
  } else {
    document.body.style.overflow = '';
  }
});

const handleEscape = (e: KeyboardEvent) => {
  if (e.key === 'Escape' && props.show) close();
};

onMounted(() => document.addEventListener('keydown', handleEscape));
onUnmounted(() => {
  document.removeEventListener('keydown', handleEscape);
  document.body.style.overflow = ''; // Garante limpeza no unmount
});
</script>

<style scoped>
.fade-enter-active {
  transition: opacity var(--modal-open-dur, 250ms) var(--modal-ease, cubic-bezier(0.22, 1, 0.36, 1));
}
.fade-leave-active {
  transition: opacity var(--modal-close-dur, 150ms) var(--modal-ease, cubic-bezier(0.22, 1, 0.36, 1));
}
.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}

.modal-scale-enter-active {
  transition:
    opacity var(--modal-open-dur, 250ms) var(--modal-ease, cubic-bezier(0.22, 1, 0.36, 1)),
    transform var(--modal-open-dur, 250ms) var(--modal-ease, cubic-bezier(0.22, 1, 0.36, 1));
  will-change: opacity, transform;
}
.modal-scale-leave-active {
  transition:
    opacity var(--modal-close-dur, 150ms) var(--modal-ease, cubic-bezier(0.22, 1, 0.36, 1)),
    transform var(--modal-close-dur, 150ms) var(--modal-ease, cubic-bezier(0.22, 1, 0.36, 1));
  will-change: opacity, transform;
}
.modal-scale-enter-from {
  opacity: 0;
  transform: scale(var(--modal-scale, 0.96)) translateY(6px);
}
.modal-scale-leave-to {
  opacity: 0;
  transform: scale(var(--modal-scale-close, 0.96));
}
</style>
