<template>
  <div class="bg-white border border-[#9EB1C9]/35 shadow-paper rounded-xl transition-[box-shadow,border-color] duration-[200ms] ease-[var(--ease-smooth-out)]">
    <div v-if="$slots.header" class="px-6 py-4 border-b border-[#9EB1C9]/20">
      <slot name="header"></slot>
    </div>
    <div class="p-6">
      <slot></slot>
    </div>
    <div v-if="$slots.footer" class="px-6 py-4 border-t border-[#9EB1C9]/20">
      <slot name="footer"></slot>
    </div>
  </div>
</template>

<script setup lang="ts">
</script>
