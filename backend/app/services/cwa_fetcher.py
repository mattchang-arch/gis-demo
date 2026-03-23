"""Fetch weather station data from CWA (Central Weather Administration) open data API."""

import os

import httpx

CWA_API_KEY = os.environ.get("CWA_API_KEY", "")
CWA_ENDPOINT = (
    "https://opendata.cwa.gov.tw/api/v1/rest/datastore/O-A0001-001"
)


def _safe_float(val) -> float | None:
    if val is None or val == "" or val == "-99" or val == "-99.0":
        return None
    try:
        return float(val)
    except (ValueError, TypeError):
        return None


def _safe_int(val) -> int | None:
    f = _safe_float(val)
    return int(f) if f is not None else None


def fetch_stations() -> list[dict]:
    """Fetch all automatic weather stations with latest observations.

    Returns list of dicts with keys:
        id, name, lat, lng, elevation, temperature, humidity,
        wind_speed, rainfall_1h, observed_at
    """
    resp = httpx.get(
        CWA_ENDPOINT,
        params={"Authorization": CWA_API_KEY},
        timeout=30,
        verify=False,
    )
    resp.raise_for_status()
    data = resp.json()

    records = data["records"]["Station"]
    stations = []
    for rec in records:
        geo = rec.get("GeoInfo", {})
        weather = rec.get("WeatherElement", {})
        # Coordinates is a list; pick WGS84
        coords = {}
        for c in geo.get("Coordinates", []):
            if c.get("CoordinateName") == "WGS84":
                coords = c
                break
        stations.append(
            {
                "id": rec["StationId"],
                "name": rec["StationName"],
                "lat": float(coords.get("StationLatitude", 0)),
                "lng": float(coords.get("StationLongitude", 0)),
                "elevation": _safe_float(geo.get("StationAltitude")),
                "temperature": _safe_float(weather.get("AirTemperature")),
                "humidity": _safe_int(weather.get("RelativeHumidity")),
                "wind_speed": _safe_float(weather.get("WindSpeed")),
                "rainfall_1h": _safe_float(
                    weather.get("Now", {}).get("Precipitation")
                ),
                "observed_at": rec.get("ObsTime", {}).get("DateTime"),
            }
        )
    return stations


if __name__ == "__main__":
    stations = fetch_stations()
    for s in stations[:5]:
        print(f"{s['id']} {s['name']}: {s['temperature']}°C ({s['lat']}, {s['lng']})")
    print(f"\nTotal: {len(stations)} stations")
