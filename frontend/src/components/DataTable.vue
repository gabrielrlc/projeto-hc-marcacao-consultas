<template>
  <div class="w-full overflow-x-auto rounded-xl border border-[#9EB1C9]/35 bg-white shadow-xs">
    <table class="w-full whitespace-no-wrap">
      <thead>
        <tr class="text-xs font-semibold tracking-wider text-left text-[#465870] uppercase border-b border-[#9EB1C9]/30 bg-[#9EB1C9]/14">
          <th v-for="header in headers" :key="header.value" class="px-4 py-2.5">{{ header.text }}</th>
          <th v-if="$slots.actions" class="px-4 py-2.5">Ações</th>
        </tr>
      </thead>
      <tbody class="bg-white divide-y divide-[#9EB1C9]/20">
        <tr v-for="item in items" :key="item.id" class="text-slate-700 transition-colors duration-[150ms] ease-[var(--ease-smooth-out)] hover:bg-[#9EB1C9]/10">
          <td v-for="header in headers" :key="header.value" class="px-4 py-3 text-sm">
            <slot :name="`cell-${header.value}`" :item="item">{{ item[header.value] }}</slot>
          </td>
          <td v-if="$slots.actions" class="px-4 py-3 text-sm">
            <slot name="actions" :item="item"></slot>
          </td>
        </tr>
        <tr v-if="items.length === 0">
          <td :colspan="headers.length + ($slots.actions ? 1 : 0)" class="px-6 py-4 text-center text-[#5A6F8C]">
            Nenhum dado encontrado.
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup lang="ts">


interface Header {
  text: string;
  value: string;
}

interface Item {
  id: number | string;
  [key: string]: any;
}

defineProps({
  headers: {
    type: Array as () => Header[],
    required: true,
  },
  items: {
    type: Array as () => Item[],
    required: true,
  },
});
</script>