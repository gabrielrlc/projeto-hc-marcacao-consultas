<template>
  <button
    :class="[buttonClass, { 'cursor-not-allowed opacity-70': loading || disabled }]"
    :disabled="loading || disabled"
    class="inline-flex items-center justify-center font-bold py-2 px-4 rounded-lg transition-[background,background-color,border-color,color,box-shadow,transform] duration-[150ms] ease-[var(--ease-smooth-out)] active:scale-[0.98] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#9EB1C9] focus-visible:ring-offset-2 cursor-pointer"
  >

    <span v-if="$slots.icon" class="mr-2">
      <slot name="icon"></slot>
    </span>
    <slot></slot>
  </button>
</template>

<script setup lang="ts">
import { computed } from 'vue';

const props = defineProps({
  variant: {
    type: String,
    default: 'primary',
  },
  disabled: {
    type: Boolean,
    default: false,
  },
  loading: {
    type: Boolean,
    default: false,
  },
});

const buttonClass = computed(() => {
  if (props.disabled || props.loading) {
    return 'bg-paper-disabled text-slate-500';
  }
  switch (props.variant) {
    case 'primary':
      return 'bg-hc-gradient-primary text-white shadow-xs hover:shadow-md hover:-translate-y-[1px] active:translate-y-0';
    case 'info':
      return 'bg-[#7389A6] hover:bg-[#5A6F8C] text-white shadow-xs hover:-translate-y-[1px] active:translate-y-0';
    case 'success':
      return 'bg-paper-success hover:bg-paper-success-hover text-white shadow-xs hover:-translate-y-[1px] active:translate-y-0';
    case 'warning':
      return 'bg-paper-warning hover:bg-paper-warning-hover text-white shadow-xs hover:-translate-y-[1px] active:translate-y-0';
    case 'danger':
      return 'bg-paper-danger hover:bg-paper-danger-hover text-white shadow-xs hover:-translate-y-[1px] active:translate-y-0';
    case 'secondary':
    default:
      return 'bg-slate-100 hover:bg-[#9EB1C9]/25 text-[#465870] border border-[#9EB1C9]/45';
  }
});
</script>