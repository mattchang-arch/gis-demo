<template>
  <q-card flat bordered>
    <q-card-section>
      <div class="text-subtitle2">範圍篩選</div>
      <div class="text-caption text-grey q-mb-sm">
        {{ active ? '點擊地圖移動中心點' : '點擊地圖設定中心點' }}
      </div>
      <q-slider
        v-model="radius"
        :min="1"
        :max="50"
        :step="1"
        label
        :label-value="`${radius} km`"
        color="primary"
      />
      <div class="text-caption text-center">半徑：{{ radius }} km</div>
    </q-card-section>
    <q-card-actions v-if="active">
      <q-btn flat color="negative" label="清除" @click="$emit('clear')" />
      <q-space />
      <div class="text-caption text-grey self-center">
        {{ resultCount }} 站
      </div>
    </q-card-actions>
  </q-card>
</template>

<script setup lang="ts">
import { computed } from "vue";

const props = defineProps<{
  modelValue: number;
  active: boolean;
  resultCount: number;
}>();

const emit = defineEmits<{
  "update:modelValue": [value: number];
  clear: [];
}>();

const radius = computed({
  get: () => props.modelValue,
  set: (v) => emit("update:modelValue", v),
});
</script>
