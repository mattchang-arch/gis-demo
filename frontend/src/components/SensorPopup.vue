<template>
  <q-card v-if="sensor" style="min-width: 220px">
    <q-card-section>
      <div class="text-h6">{{ sensor.name }}</div>
      <div class="text-caption text-grey">ID: {{ sensor.id }}</div>
    </q-card-section>
    <q-separator />
    <q-card-section>
      <q-list dense>
        <q-item v-if="sensor.temperature != null">
          <q-item-section avatar><q-icon name="thermostat" color="red" /></q-item-section>
          <q-item-section>{{ sensor.temperature }}°C</q-item-section>
        </q-item>
        <q-item v-if="sensor.humidity != null">
          <q-item-section avatar><q-icon name="water_drop" color="blue" /></q-item-section>
          <q-item-section>{{ sensor.humidity }}%</q-item-section>
        </q-item>
        <q-item v-if="sensor.wind_speed != null">
          <q-item-section avatar><q-icon name="air" color="teal" /></q-item-section>
          <q-item-section>{{ sensor.wind_speed }} m/s</q-item-section>
        </q-item>
        <q-item v-if="sensor.rainfall_1h != null">
          <q-item-section avatar><q-icon name="umbrella" color="indigo" /></q-item-section>
          <q-item-section>{{ sensor.rainfall_1h }} mm/h</q-item-section>
        </q-item>
        <q-item v-if="sensor.elevation != null">
          <q-item-section avatar><q-icon name="terrain" color="brown" /></q-item-section>
          <q-item-section>{{ sensor.elevation }} m</q-item-section>
        </q-item>
      </q-list>
    </q-card-section>
    <q-card-section v-if="sensor.observed_at" class="text-caption text-grey q-pt-none">
      觀測時間：{{ formatTime(sensor.observed_at) }}
    </q-card-section>
  </q-card>
</template>

<script setup lang="ts">
import type { Sensor } from "../composables/useSensors";

defineProps<{ sensor: Sensor | null }>();

function formatTime(iso: string): string {
  return new Date(iso).toLocaleString("zh-TW", {
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
  });
}
</script>
