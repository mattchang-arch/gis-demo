<template>
  <q-card flat bordered>
    <q-card-section class="q-pb-xs">
      <div class="row items-center no-wrap">
        <q-icon name="warning" color="negative" size="sm" class="q-mr-sm" />
        <div class="text-subtitle2">防災警報</div>
        <q-space />
        <q-badge :color="alerts.length > 0 ? 'negative' : 'positive'" :label="alerts.length > 0 ? `${alerts.length} 站` : '正常'" />
      </div>
      <div class="text-caption text-grey q-mt-xs">
        高溫 ≥35°C ｜ 強風 ≥10m/s ｜ 大雨 ≥10mm/h
      </div>
    </q-card-section>
    <q-separator v-if="alerts.length > 0" />
    <q-list v-if="alerts.length > 0" dense class="alert-list">
      <q-item
        v-for="a in alerts"
        :key="a.sensor.id"
        clickable
        @click="$emit('select', a.sensor)"
      >
        <q-item-section>
          <q-item-label>{{ a.sensor.name }}</q-item-label>
          <q-item-label caption>
            <q-badge
              v-for="label in a.labels"
              :key="label"
              :color="badgeColor(a.types[a.labels.indexOf(label)])"
              :label="label"
              class="q-mr-xs"
              dense
            />
            <span class="q-ml-xs">
              {{ a.sensor.temperature != null ? `${a.sensor.temperature}°C` : '' }}
              {{ a.sensor.wind_speed != null ? `${a.sensor.wind_speed}m/s` : '' }}
              {{ a.sensor.rainfall_1h != null && a.sensor.rainfall_1h > 0 ? `${a.sensor.rainfall_1h}mm` : '' }}
            </span>
          </q-item-label>
        </q-item-section>
      </q-item>
    </q-list>
  </q-card>
</template>

<script setup lang="ts">
import type { Alert, AlertType, Sensor } from "../composables/useSensors";

defineProps<{ alerts: Alert[] }>();
defineEmits<{ select: [sensor: Sensor] }>();

function badgeColor(type: AlertType): string {
  switch (type) {
    case "high_temp": return "red";
    case "strong_wind": return "purple";
    case "heavy_rain": return "blue";
  }
}
</script>

<style scoped>
.alert-list {
  max-height: 300px;
  overflow-y: auto;
}
</style>
