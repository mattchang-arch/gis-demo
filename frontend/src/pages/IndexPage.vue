<template>
  <q-page style="position: relative; padding: 0">
    <q-banner v-if="error" class="bg-negative text-white absolute-top" style="z-index: 1000">
      無法載入資料：{{ error }}
      <template #action>
        <q-btn flat label="重試" @click="load" />
      </template>
    </q-banner>

    <q-inner-loading :showing="loading" style="z-index: 999" />

    <MapView
      ref="mapRef"
      :sensors="sensors"
      :filter-center="filterCenter"
      :filter-radius="radiusKm * 1000"
      :alert-ids="alertIds"
      @select="selectedSensor = $event"
      @map-click="onMapClick"
    />

    <!-- Floating control panel -->
    <div class="control-panel">
      <AlertPanel
        :alerts="alerts"
        @select="onAlertSelect"
      />
      <RangeFilter
        v-model="radiusKm"
        :active="!!filterCenter"
        :result-count="sensors.length"
        @clear="clearFilter"
        class="q-mt-sm"
      />
      <SensorPopup v-if="selectedSensor" :sensor="selectedSensor" class="q-mt-sm" />
    </div>
  </q-page>
</template>

<script setup lang="ts">
import { ref, watch, computed, onMounted } from "vue";
import MapView from "../components/MapView.vue";
import SensorPopup from "../components/SensorPopup.vue";
import RangeFilter from "../components/RangeFilter.vue";
import AlertPanel from "../components/AlertPanel.vue";
import { useSensors, getAlerts, type Sensor } from "../composables/useSensors";

const { sensors, loading, error, fetchAll, fetchWithin } = useSensors();

const mapRef = ref<InstanceType<typeof MapView>>();
const selectedSensor = ref<Sensor | null>(null);
const filterCenter = ref<[number, number] | null>(null);
const radiusKm = ref(10);

const alerts = computed(() => getAlerts(sensors.value));
const alertIds = computed(() => new Set(alerts.value.map((a) => a.sensor.id)));

async function load() {
  if (filterCenter.value) {
    await fetchWithin(
      filterCenter.value[0],
      filterCenter.value[1],
      radiusKm.value * 1000
    );
  } else {
    await fetchAll();
  }
}

function onMapClick(latlng: { lat: number; lng: number }) {
  filterCenter.value = [latlng.lat, latlng.lng];
  selectedSensor.value = null;
}

function onAlertSelect(sensor: Sensor) {
  selectedSensor.value = sensor;
  mapRef.value?.flyTo(sensor.lat, sensor.lng);
}

function clearFilter() {
  filterCenter.value = null;
  selectedSensor.value = null;
}

watch([filterCenter, radiusKm], () => {
  if (filterCenter.value) {
    fetchWithin(
      filterCenter.value[0],
      filterCenter.value[1],
      radiusKm.value * 1000
    );
  }
});

watch(filterCenter, (val) => {
  if (!val) fetchAll();
});

onMounted(load);
</script>

<style scoped>
.q-page {
  height: calc(100vh - 50px) !important;
  min-height: 0 !important;
}

.control-panel {
  position: absolute;
  top: 12px;
  right: 12px;
  z-index: 1000;
  width: 280px;
}

@media (max-width: 600px) {
  .control-panel {
    top: auto;
    bottom: 12px;
    right: 12px;
    left: 12px;
    width: auto;
  }
}
</style>
