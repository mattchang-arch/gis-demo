import { ref } from "vue";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export interface Sensor {
  id: string;
  name: string;
  lat: number;
  lng: number;
  elevation: number | null;
  temperature: number | null;
  humidity: number | null;
  wind_speed: number | null;
  rainfall_1h: number | null;
  observed_at: string | null;
}

export function useSensors() {
  const sensors = ref<Sensor[]>([]);
  const loading = ref(false);
  const error = ref<string | null>(null);

  async function fetchAll() {
    loading.value = true;
    error.value = null;
    try {
      const res = await fetch(`${API_URL}/api/sensors`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      sensors.value = await res.json();
    } catch (e: any) {
      error.value = e.message;
    } finally {
      loading.value = false;
    }
  }

  async function fetchWithin(lat: number, lng: number, radiusM: number) {
    loading.value = true;
    error.value = null;
    try {
      const res = await fetch(`${API_URL}/api/sensors/within`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ lat, lng, radius_m: radiusM }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      sensors.value = await res.json();
    } catch (e: any) {
      error.value = e.message;
    } finally {
      loading.value = false;
    }
  }

  return { sensors, loading, error, fetchAll, fetchWithin };
}

export type AlertType = "high_temp" | "strong_wind" | "heavy_rain";

export interface Alert {
  sensor: Sensor;
  types: AlertType[];
  labels: string[];
}

const THRESHOLDS = {
  high_temp: 35,
  strong_wind: 10,
  heavy_rain: 10,
} as const;

const ALERT_LABELS: Record<AlertType, string> = {
  high_temp: "高溫",
  strong_wind: "強風",
  heavy_rain: "大雨",
};

export function getAlerts(sensors: Sensor[]): Alert[] {
  const alerts: Alert[] = [];
  for (const s of sensors) {
    const types: AlertType[] = [];
    if (s.temperature != null && s.temperature >= THRESHOLDS.high_temp)
      types.push("high_temp");
    if (s.wind_speed != null && s.wind_speed >= THRESHOLDS.strong_wind)
      types.push("strong_wind");
    if (s.rainfall_1h != null && s.rainfall_1h >= THRESHOLDS.heavy_rain)
      types.push("heavy_rain");
    if (types.length > 0) {
      alerts.push({
        sensor: s,
        types,
        labels: types.map((t) => ALERT_LABELS[t]),
      });
    }
  }
  return alerts;
}
