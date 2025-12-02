<script setup lang="ts">
import { ref, reactive } from 'vue';
import { api } from '@/api';
import type { 
  UserProfile, 
  PredictResponse, 
  InverseResponse, 
  CompareResponse,
  Scenario 
} from '@/api';
// Estado
const activeTab = ref<'predict' | 'inverse' | 'compare'>('predict');
const loading = ref(false);
const error = ref('');

// Perfil del usuario (compartido entre todos los tabs)
const userProfile = reactive<UserProfile>({
  age: 27,
  gender: 'male',
  height: 175,
  weight: 75
});

// Tab 1: Prediccion Directa
const exerciseDuration = ref(30);
const exerciseHeartRate = ref(120);
const predictResult = ref<PredictResponse['data'] | null>(null);

// Tab 2: Prediccion Inversa
const targetCalories = ref(500);
const inverseResult = ref<InverseResponse['data'] | null>(null);

// Tab 3: Comparar Escenarios
const scenarios = reactive<Scenario[]>([
  { id: 'scenario_1', name: 'Cardio Ligero', duration: 30, heart_rate: 105 },
  { id: 'scenario_2', name: 'HIIT Intenso', duration: 20, heart_rate: 155 }
]);
const compareResult = ref<CompareResponse['data'] | null>(null);

// Funciones
async function handlePredict() {
  loading.value = true;
  error.value = '';
  predictResult.value = null;

  try {
    const response = await api.predict({
      user_profile: userProfile,
      exercise_params: {
        duration: exerciseDuration.value,
        heart_rate: exerciseHeartRate.value
      }
    });
    predictResult.value = response.data;
  } catch (e: any) {
    error.value = e.message;
  } finally {
    loading.value = false;
  }
}

async function handleInverse() {
  loading.value = true;
  error.value = '';
  inverseResult.value = null;

  try {
    const response = await api.inverse({
      user_profile: userProfile,
      target_calories: targetCalories.value
    });
    inverseResult.value = response.data;
  } catch (e: any) {
    error.value = e.message;
  } finally {
    loading.value = false;
  }
}

async function handleCompare() {
  loading.value = true;
  error.value = '';
  compareResult.value = null;

  try {
    const response = await api.compare({
      user_profile: userProfile,
      scenarios: scenarios
    });
    compareResult.value = response.data;
  } catch (e: any) {
    error.value = e.message;
  } finally {
    loading.value = false;
  }
}

function addScenario() {
  scenarios.push({
    id: `scenario_${scenarios.length + 1}`,
    name: `Escenario ${scenarios.length + 1}`,
    duration: 30,
    heart_rate: 120
  });
}

function removeScenario(index: number) {
  scenarios.splice(index, 1);
}

function getIntensityColor(intensity: string) {
  const colors: Record<string, string> = {
    light: 'text-green-600',
    moderate: 'text-yellow-600',
    high: 'text-red-600'
  };
  return colors[intensity] || 'text-gray-600';
}

function getIntensityLabel(intensity: string) {
  const labels: Record<string, string> = {
    light: 'Ligero',
    moderate: 'Moderado',
    high: 'Intenso'
  };
  return labels[intensity] || intensity;
}
</script>

<template>
  <div class="max-w-6xl mx-auto p-6 space-y-6">
    <!-- Header -->
    <div class="text-center space-y-2">
      <h1 class="text-4xl font-bold">CalorieCoach AI</h1>
      <p class="text-gray-600">Sistema Inteligente de Prediccion de Calorias</p>
    </div>

    <!-- Perfil del Usuario -->
    <div class="bg-white p-6 rounded-lg shadow-md space-y-4">
      <h2 class="text-xl font-semibold">Tu Perfil</h2>
      <div class="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div>
          <label class="block text-sm font-medium mb-1">Edad</label>
          <input 
            v-model.number="userProfile.age" 
            type="number" 
            class="w-full px-3 py-2 border rounded-md"
            min="18"
            max="100"
          />
        </div>
        <div>
          <label class="block text-sm font-medium mb-1">Genero</label>
          <select v-model="userProfile.gender" class="w-full px-3 py-2 border rounded-md">
            <option value="male">Hombre</option>
            <option value="female">Mujer</option>
          </select>
        </div>
        <div>
          <label class="block text-sm font-medium mb-1">Altura (cm)</label>
          <input 
            v-model.number="userProfile.height" 
            type="number" 
            class="w-full px-3 py-2 border rounded-md"
            min="120"
            max="250"
          />
        </div>
        <div>
          <label class="block text-sm font-medium mb-1">Peso (kg)</label>
          <input 
            v-model.number="userProfile.weight" 
            type="number" 
            class="w-full px-3 py-2 border rounded-md"
            min="30"
            max="200"
          />
        </div>
      </div>
    </div>

    <!-- Tabs -->
    <div class="bg-white rounded-lg shadow-md">
      <div class="border-b flex">
        <button
          @click="activeTab = 'predict'"
          :class="[
            'flex-1 px-6 py-3 font-medium transition-colors',
            activeTab === 'predict' 
              ? 'border-b-2 border-blue-600 text-blue-600' 
              : 'text-gray-600 hover:text-blue-900'
          ]"
        >
          Prediccion Directa
        </button>
        <button
          @click="activeTab = 'inverse'"
          :class="[
            'flex-1 px-6 py-3 font-medium transition-colors',
            activeTab === 'inverse' 
              ? 'border-b-2 border-blue-600 text-blue-600' 
              : 'text-gray-600 hover:text-blue-900'
          ]"
        >
          Prediccion Inversa
        </button>
        <button
          @click="activeTab = 'compare'"
          :class="[
            'flex-1 px-6 py-3 font-medium transition-colors',
            activeTab === 'compare' 
              ? 'border-b-2 border-blue-600 text-blue-600' 
              : 'text-gray-600 hover:text-blue-900'
          ]"
        >
          Comparar Escenarios
        </button>
      </div>

      <!-- Tab Content -->
      <div class="p-6">
        <!-- Error Message -->
        <div v-if="error" class="mb-4 p-4 bg-red-50 text-red-700 rounded-md">
          {{ error }}
        </div>

        <!-- Tab 1: Prediccion Directa -->
        <div v-if="activeTab === 'predict'" class="space-y-6">
          <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label class="block text-sm font-medium mb-2">Duracion (minutos)</label>
              <input 
                v-model.number="exerciseDuration" 
                type="number" 
                class="w-full px-4 py-2 border rounded-md"
                min="1"
                max="300"
              />
            </div>
            <div>
              <label class="block text-sm font-medium mb-2">Frecuencia Cardiaca (bpm)</label>
              <input 
                v-model.number="exerciseHeartRate" 
                type="number" 
                class="w-full px-4 py-2 border rounded-md"
                min="60"
                max="220"
              />
            </div>
          </div>

          <button
            @click="handlePredict"
            :disabled="loading"
            class="w-full bg-blue-600 hover:bg-blue-700 disabled:bg-blue-400 font-semibold py-3 rounded-md transition-colors"
          >
            {{ loading ? 'Calculando...' : 'Calcular Calorias' }}
          </button>

          <!-- Resultado -->
          <div v-if="predictResult" class="mt-6 p-6 bg-blue-50 rounded-lg space-y-3">
            <h3 class="text-2xl font-bold text-blue-900">
              {{ predictResult.calories_burned.toFixed(1) }} calorias
            </h3>
            <div class="grid grid-cols-2 gap-4 text-sm">
              <div>
                <span class="text-gray-600">Esfuerzo:</span>
                <span class="font-semibold ml-2">{{ predictResult.effort_percentage.toFixed(1) }}%</span>
              </div>
              <div>
                <span class="text-gray-600">Intensidad:</span>
                <span :class="['font-semibold ml-2', getIntensityColor(predictResult.intensity_level)]">
                  {{ getIntensityLabel(predictResult.intensity_level) }}
                </span>
              </div>
              <div>
                <span class="text-gray-600">Zona HR:</span>
                <span class="font-semibold ml-2">{{ predictResult.heart_rate_zone }}</span>
              </div>
              <div>
                <span class="text-gray-600">HR Maxima:</span>
                <span class="font-semibold ml-2">{{ predictResult.max_heart_rate }} bpm</span>
              </div>
            </div>
          </div>
        </div>

        <!-- Tab 2: Prediccion Inversa -->
        <div v-if="activeTab === 'inverse'" class="space-y-6">
          <div>
            <label class="block text-sm font-medium mb-2">Meta de Calorias</label>
            <input 
              v-model.number="targetCalories" 
              type="number" 
              class="w-full px-4 py-2 border rounded-md"
              min="50"
              max="2000"
            />
          </div>

          <button
            @click="handleInverse"
            :disabled="loading"
            class="w-full bg-green-600 hover:bg-green-700 disabled:bg-gray-400  font-semibold py-3 rounded-md transition-colors"
          >
            {{ loading ? 'Calculando...' : 'Generar Plan de Ejercicio' }}
          </button>

          <!-- Resultado -->
          <div v-if="inverseResult" class="mt-6 space-y-4">
            <div class="text-center p-4 bg-gray-100 rounded-md">
              <p class="text-sm text-gray-600">Meta</p>
              <p class="text-2xl font-bold">{{ inverseResult.target_calories }} calorias</p>
            </div>

            <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div 
                v-for="option in inverseResult.options" 
                :key="option.id"
                :class="[
                  'p-4 rounded-lg border-2',
                  option.is_recommended 
                    ? 'border-green-500 bg-green-50' 
                    : 'border-gray-200 bg-white'
                ]"
              >
                <div class="text-center space-y-2">
                  <div :class="['text-lg font-bold', getIntensityColor(option.intensity)]">
                    {{ getIntensityLabel(option.intensity) }}
                  </div>
                  <div v-if="option.is_recommended" class="text-xs text-green-600 font-semibold">
                    RECOMENDADO
                  </div>
                  <div class="text-2xl font-bold text-gray-900">
                    {{ option.duration_minutes.toFixed(0) }} min
                  </div>
                  <div class="text-sm text-gray-600 space-y-1">
                    <div>{{ option.heart_rate_avg }} bpm</div>
                    <div>{{ option.effort_percentage }}% esfuerzo</div>
                    <div>{{ option.calories_predicted.toFixed(0) }} cal</div>
                  </div>
                </div>
              </div>
            </div>

            <div class="p-4 bg-blue-50 rounded-md text-center text-sm">
              {{ inverseResult.recommendation }}
            </div>
          </div>
        </div>

        <!-- Tab 3: Comparar Escenarios -->
        <div v-if="activeTab === 'compare'" class="space-y-6">
          <div class="space-y-4">
            <div 
              v-for="(scenario, index) in scenarios" 
              :key="scenario.id"
              class="flex gap-4 items-end"
            >
              <div class="flex-1 grid grid-cols-3 gap-4">
                <div>
                  <label class="block text-sm font-medium mb-1">Nombre</label>
                  <input 
                    v-model="scenario.name" 
                    type="text" 
                    class="w-full px-3 py-2 border rounded-md"
                  />
                </div>
                <div>
                  <label class="block text-sm font-medium mb-1">Duracion (min)</label>
                  <input 
                    v-model.number="scenario.duration" 
                    type="number" 
                    class="w-full px-3 py-2 border rounded-md"
                  />
                </div>
                <div>
                  <label class="block text-sm font-medium mb-1">HR (bpm)</label>
                  <input 
                    v-model.number="scenario.heart_rate" 
                    type="number" 
                    class="w-full px-3 py-2 border rounded-md"
                  />
                </div>
              </div>
              <button
                v-if="scenarios.length > 2"
                @click="removeScenario(index)"
                class="px-4 py-2 text-red-600 hover:bg-red-50 rounded-md"
              >
                Eliminar
              </button>
            </div>
          </div>

          <button
            v-if="scenarios.length < 5"
            @click="addScenario"
            class="w-full py-2 border-2 border-dashed border-gray-300 text-gray-600 rounded-md hover:border-gray-400 hover:text-gray-700"
          >
            + Agregar Escenario
          </button>

          <button
            @click="handleCompare"
            :disabled="loading"
            class="w-full bg-purple-600 hover:bg-purple-700 disabled:bg-gray-400 font-semibold py-3 rounded-md transition-colors"
          >
            {{ loading ? 'Comparando...' : 'Comparar Escenarios' }}
          </button>

          <!-- Resultado -->
          <div v-if="compareResult" class="mt-6 space-y-4">
            <!-- Comparacion destacada -->
            <div class="grid grid-cols-3 gap-4 text-center">
              <div class="p-3 bg-yellow-50 rounded-md">
                <p class="text-xs text-gray-600 mb-1">Mas Eficiente</p>
                <p class="font-semibold text-yellow-700">{{ compareResult.comparison.most_efficient }}</p>
              </div>
              <div class="p-3 bg-red-50 rounded-md">
                <p class="text-xs text-gray-600 mb-1">Mas Calorias</p>
                <p class="font-semibold text-red-700">{{ compareResult.comparison.most_calories }}</p>
              </div>
              <div class="p-3 bg-green-50 rounded-md">
                <p class="text-xs text-gray-600 mb-1">Mas Comodo</p>
                <p class="font-semibold text-green-700">{{ compareResult.comparison.most_comfortable }}</p>
              </div>
            </div>

            <!-- Tabla de resultados -->
            <div class="overflow-x-auto">
              <table class="w-full border-collapse">
                <thead>
                  <tr class="bg-gray-100">
                    <th class="px-4 py-2 text-left">Escenario</th>
                    <th class="px-4 py-2 text-right">Calorias</th>
                    <th class="px-4 py-2 text-right">Eficiencia</th>
                    <th class="px-4 py-2 text-right">Esfuerzo</th>
                    <th class="px-4 py-2 text-center">Intensidad</th>
                  </tr>
                </thead>
                <tbody>
                  <tr 
                    v-for="pred in compareResult.predictions" 
                    :key="pred.scenario_id"
                    class="border-b hover:bg-gray-50"
                  >
                    <td class="px-4 py-3 font-medium">{{ pred.scenario_name }}</td>
                    <td class="px-4 py-3 text-right">{{ pred.calories_burned.toFixed(1) }}</td>
                    <td class="px-4 py-3 text-right">{{ pred.efficiency.toFixed(1) }} cal/min</td>
                    <td class="px-4 py-3 text-right">{{ pred.effort_percentage.toFixed(1) }}%</td>
                    <td class="px-4 py-3 text-center">
                      <span :class="['font-semibold', getIntensityColor(pred.intensity_level)]">
                        {{ getIntensityLabel(pred.intensity_level) }}
                      </span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
/* Estilos adicionales si necesitas */
</style>