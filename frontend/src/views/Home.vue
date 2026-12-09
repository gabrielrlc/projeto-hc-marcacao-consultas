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
        <p class="text-gray-700 leading-relaxed">
          Bem-vindo à <strong>Triagem de Exames</strong> da Central de Marcação do HC-UFPE. O sistema
          cruza as respostas do Google Forms com o AGHU, prioriza a fila por critérios clínicos e
          acompanha a confirmação de 24 horas de cada paciente.
        </p>

        <template v-if="authStore.isAuthenticated">
          <div class="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4 pt-2">
            <router-link
              v-for="atalho in atalhos"
              :key="atalho.to"
              :to="atalho.to"
              class="p-4 bg-gray-50 hover:bg-white border border-gray-200 hover:border-gray-300 rounded-xl space-y-1 hover:shadow-md transition-all duration-200 group block"
            >
              <h3 class="font-bold text-gray-800 group-hover:text-paper-text flex items-center gap-2">
                <component :is="atalho.icone" class="h-5 w-5 text-gray-600 group-hover:text-paper-text transition-colors" />
                {{ atalho.titulo }}
              </h3>
              <p class="text-xs text-gray-500">{{ atalho.descricao }}</p>
            </router-link>
          </div>
        </template>

        <div v-else class="rounded-xl border border-gray-200 bg-gray-50 p-4 text-sm text-gray-600">
          Acesso restrito à equipe da Central de Marcação.
          <router-link to="/login" class="font-semibold text-paper-text underline">Entre com seu usuário corporativo</router-link>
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
