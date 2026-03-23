<template>
  <div ref="mapContainer" style="position: absolute; inset: 0"></div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch, computed } from "vue";
import { useQuasar } from "quasar";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import type { Sensor } from "../composables/useSensors";

const props = defineProps<{
  sensors: Sensor[];
  filterCenter: [number, number] | null;
  filterRadius: number;
  alertIds: Set<string>;
}>();

const emit = defineEmits<{
  select: [sensor: Sensor];
  mapClick: [latlng: { lat: number; lng: number }];
}>();

function flyTo(lat: number, lng: number) {
  if (map) map.flyTo([lat, lng], 13, { duration: 0.8 });
}

defineExpose({ flyTo });

const $q = useQuasar();
const mapContainer = ref<HTMLElement>();

let map: L.Map;
let tileLayer: L.TileLayer;
let markerGroup: L.LayerGroup;
let filterCircle: L.Circle | null = null;
let centerMarker: L.CircleMarker | null = null;

const lightTile = "https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png";
const darkTile = "https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png";

function tempToColor(temp: number | null): string {
  if (temp == null) return "#999";
  const t = Math.max(0, Math.min(40, temp));
  const ratio = t / 40;
  const r = Math.round(255 * ratio);
  const b = Math.round(255 * (1 - ratio));
  return `rgb(${r},80,${b})`;
}

onMounted(() => {
  if (!mapContainer.value) return;

  map = L.map(mapContainer.value).setView([23.5, 121], 7);
  tileLayer = L.tileLayer($q.dark.isActive ? darkTile : lightTile, {
    attribution: '&copy; <a href="https://www.openstreetmap.org/">OSM</a>',
  }).addTo(map);

  markerGroup = L.layerGroup().addTo(map);

  map.on("click", (e) => {
    emit("mapClick", { lat: e.latlng.lat, lng: e.latlng.lng });
  });

  updateMarkers();
});

function updateMarkers() {
  if (!markerGroup) return;
  markerGroup.clearLayers();

  for (const s of props.sensors) {
    const isAlert = props.alertIds.has(s.id);
    const color = isAlert ? "#ff1744" : tempToColor(s.temperature);
    const marker = L.circleMarker([s.lat, s.lng], {
      radius: isAlert ? 8 : 6,
      fillColor: color,
      color: isAlert ? "#ff1744" : "white",
      weight: isAlert ? 2 : 1.5,
      fillOpacity: isAlert ? 1 : 0.9,
      className: isAlert ? "alert-pulse" : "",
      bubblingMouseEvents: false,
    });
    marker.bindTooltip(
      `${s.name} ${s.temperature != null ? s.temperature + "°C" : ""}`
    );
    marker.on("click", () => emit("select", s));
    markerGroup.addLayer(marker);
  }
}

function updateFilter() {
  if (filterCircle) {
    map.removeLayer(filterCircle);
    filterCircle = null;
  }
  if (centerMarker) {
    map.removeLayer(centerMarker);
    centerMarker = null;
  }

  if (props.filterCenter) {
    filterCircle = L.circle(props.filterCenter, {
      radius: props.filterRadius,
      color: "#1976D2",
      fillOpacity: 0.1,
    }).addTo(map);

    centerMarker = L.circleMarker(props.filterCenter, {
      radius: 6,
      fillColor: "#1976D2",
      color: "white",
      weight: 2,
      fillOpacity: 1,
    }).addTo(map);
  }
}

watch(() => [props.sensors, props.alertIds], updateMarkers);
watch(() => [props.filterCenter, props.filterRadius], updateFilter);
watch(
  () => $q.dark.isActive,
  (dark) => {
    if (!tileLayer || !map) return;
    tileLayer.setUrl(dark ? darkTile : lightTile);
  }
);
</script>
