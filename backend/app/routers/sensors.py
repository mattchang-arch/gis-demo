from datetime import datetime

from fastapi import APIRouter, Depends, Query
from geoalchemy2.functions import ST_MakeEnvelope, ST_X, ST_Y
from pydantic import BaseModel
from sqlalchemy import desc, text
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.sensor import Observation, Sensor

router = APIRouter()


class SensorResponse(BaseModel):
    id: str
    name: str
    lat: float
    lng: float
    elevation: float | None
    temperature: float | None
    humidity: int | None
    wind_speed: float | None
    rainfall_1h: float | None
    observed_at: datetime | None


class ObservationResponse(BaseModel):
    temperature: float | None
    humidity: int | None
    wind_speed: float | None
    rainfall_1h: float | None
    observed_at: datetime


class WithinQuery(BaseModel):
    lat: float
    lng: float
    radius_m: float


class BboxQuery(BaseModel):
    min_lat: float
    min_lng: float
    max_lat: float
    max_lng: float


def _sensor_to_response(s: Sensor) -> SensorResponse:
    return SensorResponse(
        id=s.id,
        name=s.name,
        lat=float(s.lat_) if hasattr(s, "lat_") else 0,
        lng=float(s.lng_) if hasattr(s, "lng_") else 0,
        elevation=s.elevation,
        temperature=s.latest_temperature,
        humidity=s.latest_humidity,
        wind_speed=s.latest_wind_speed,
        rainfall_1h=s.latest_rainfall_1h,
        observed_at=s.latest_observed_at,
    )


@router.get("/sensors", response_model=list[SensorResponse])
def list_sensors(db: Session = Depends(get_db)):
    rows = (
        db.query(
            Sensor,
            ST_Y(Sensor.location).label("lat_"),
            ST_X(Sensor.location).label("lng_"),
        )
        .all()
    )
    results = []
    for sensor, lat, lng in rows:
        results.append(
            SensorResponse(
                id=sensor.id,
                name=sensor.name,
                lat=float(lat),
                lng=float(lng),
                elevation=sensor.elevation,
                temperature=sensor.latest_temperature,
                humidity=sensor.latest_humidity,
                wind_speed=sensor.latest_wind_speed,
                rainfall_1h=sensor.latest_rainfall_1h,
                observed_at=sensor.latest_observed_at,
            )
        )
    return results


@router.get("/sensors/{sensor_id}", response_model=list[ObservationResponse])
def get_sensor_history(
    sensor_id: str,
    limit: int = Query(default=100, le=1000),
    db: Session = Depends(get_db),
):
    observations = (
        db.query(Observation)
        .filter(Observation.sensor_id == sensor_id)
        .order_by(desc(Observation.observed_at))
        .limit(limit)
        .all()
    )
    return [
        ObservationResponse(
            temperature=o.temperature,
            humidity=o.humidity,
            wind_speed=o.wind_speed,
            rainfall_1h=o.rainfall_1h,
            observed_at=o.observed_at,
        )
        for o in observations
    ]


@router.post("/sensors/within", response_model=list[SensorResponse])
def sensors_within(query: WithinQuery, db: Session = Depends(get_db)):
    rows = (
        db.query(
            Sensor,
            ST_Y(Sensor.location).label("lat_"),
            ST_X(Sensor.location).label("lng_"),
        )
        .filter(
            text(
                "ST_DWithin(location::geography, "
                "ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)::geography, :radius)"
            ).bindparams(lng=query.lng, lat=query.lat, radius=query.radius_m)
        )
        .all()
    )
    results = []
    for sensor, lat, lng in rows:
        results.append(
            SensorResponse(
                id=sensor.id,
                name=sensor.name,
                lat=float(lat),
                lng=float(lng),
                elevation=sensor.elevation,
                temperature=sensor.latest_temperature,
                humidity=sensor.latest_humidity,
                wind_speed=sensor.latest_wind_speed,
                rainfall_1h=sensor.latest_rainfall_1h,
                observed_at=sensor.latest_observed_at,
            )
        )
    return results


@router.post("/sensors/bbox", response_model=list[SensorResponse])
def sensors_bbox(query: BboxQuery, db: Session = Depends(get_db)):
    envelope = ST_MakeEnvelope(
        query.min_lng, query.min_lat, query.max_lng, query.max_lat, 4326
    )
    rows = (
        db.query(
            Sensor,
            ST_Y(Sensor.location).label("lat_"),
            ST_X(Sensor.location).label("lng_"),
        )
        .filter(Sensor.location.ST_Within(envelope))
        .all()
    )
    results = []
    for sensor, lat, lng in rows:
        results.append(
            SensorResponse(
                id=sensor.id,
                name=sensor.name,
                lat=float(lat),
                lng=float(lng),
                elevation=sensor.elevation,
                temperature=sensor.latest_temperature,
                humidity=sensor.latest_humidity,
                wind_speed=sensor.latest_wind_speed,
                rainfall_1h=sensor.latest_rainfall_1h,
                observed_at=sensor.latest_observed_at,
            )
        )
    return results
