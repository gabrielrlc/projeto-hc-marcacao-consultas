<template>
  <div class="space-y-6">
    <Card>
      <template #header>
        <div class="flex items-center space-x-3">
          <HomeIcon class="h-7 w-7 text-paper-text" />
          <h1 class="text-2xl font-bold text-paper-text">Página Inicial</h1>
        </div>
      </template>
      <div class="space-y-4">
        <p class="text-slate-700 leading-relaxed">
          Bem-vindo ao <strong class="text-[#465870]">Fila HC</strong> da Central de Marcação do HC-UFPE. O sistema
          cruza as respostas do Google Forms com o AGHU, prioriza a fila por critérios clínicos e
          acompanha a confirmação de 24 horas de cada paciente.
        </p>

        <template v-if="authStore.isAuthenticated">
          <div class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4 pt-2 t-stagger">
            <router-link
              v-for="atalho in atalhos"
              :key="atalho.to"
              :to="atalho.to"
              class="t-stagger-item p-4 bg-white hover:bg-[#9EB1C9]/8 border border-[#9EB1C9]/35 hover:border-[#7389A6] rounded-xl space-y-1.5 hover:shadow-md hover:-translate-y-0.5 transition-[transform,background-color,border-color,box-shadow] duration-[250ms] ease-[var(--ease-smooth-out)] group block"
            >
              <h3 class="font-bold text-[#465870] group-hover:text-[#465870] flex items-center gap-2">
                <component :is="atalho.icone" class="h-5 w-5 text-[#5A6F8C] group-hover:text-[#465870] transition-colors duration-[150ms]" />
                {{ atalho.titulo }}
              </h3>
              <p class="text-xs text-slate-600 leading-relaxed">{{ atalho.descricao }}</p>
            </router-link>
          </div>
        </template>

        <div v-else class="rounded-xl border border-[#9EB1C9]/40 bg-[#9EB1C9]/10 p-4 text-sm text-[#465870]">
          Acesso restrito à equipe da Central de Marcação.
          <router-link to="/login" class="font-semibold text-[#465870] hover:text-[#5A6F8C] underline">Entre com seu usuário corporativo</router-link>
          para acessar a fila.
        </div>
      </div>
    </Card>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue';
import Card from '../components/Card.vue';
import { useAuthStore } from '../stores/auth';
import {
  HomeIcon,
  QueueListIcon,
  ArrowUpTrayIcon,
  AdjustmentsHorizontalIcon,
  ChartBarIcon,
  Cog6ToothIcon,
} from '@heroicons/vue/24/outline';

const authStore = useAuthStore();

const atalhos = computed(() => [
  {
    to: '/fila',
    icone: QueueListIcon,
    titulo: 'Fila de Exames',
    descricao: 'Pacientes ordenados por prioridade clínica, com alertas de conflito, preparo e confirmação em 24h.',
  },
  {
    to: '/importacao',
    icone: ArrowUpTrayIcon,
    titulo: 'Importação Forms',
    descricao: 'Envie a planilha do Google Forms e veja o relatório de higienização contra o AGHU.',
  },
  {
    to: '/regras',
    icone: AdjustmentsHorizontalIcon,
    titulo: 'Regras de Triagem',
    descricao: 'Pesos de prioridade, regras por exame e matriz de incompatibilidades.',
  },
  {
    to: '/dashboard',
    icone: ChartBarIcon,
    titulo: 'Dashboard KPIs',
    descricao: 'Indicadores da fila, confirmações em 24h, higienização e demanda de TFD.',
  },
  {
    to: '/configuracoes',
    icone: Cog6ToothIcon,
    titulo: 'Configurações',
    descricao: 'Perfil do usuário, grupos de acesso e trilha de auditoria.',
  },
]);
</script>
