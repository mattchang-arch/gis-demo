"""Seed database with weather station data from CWA API."""

from datetime import datetime

from geoalchemy2.shape import from_shape
from shapely.geometry import Point
from sqlalchemy import text

from app.database import SessionLocal, engine, Base
from app.models.sensor import Observation, Sensor
from app.services.cwa_fetcher import fetch_stations


def seed():
    # Ensure PostGIS extension BEFORE creating tables
    with engine.connect() as conn:
        conn.execute(text("CREATE EXTENSION IF NOT EXISTS postgis"))
        conn.commit()

    Base.metadata.create_all(bind=engine)

    stations = fetch_stations()
    print(f"Fetched {len(stations)} stations from CWA")

    db = SessionLocal()
    try:
        for s in stations:
            if not s["lat"] or not s["lng"]:
                continue

            location = from_shape(Point(s["lng"], s["lat"]), srid=4326)
            observed_at = (
                datetime.fromisoformat(s["observed_at"]) if s["observed_at"] else None
            )

            # Upsert sensor
            sensor = db.get(Sensor, s["id"])
            if sensor is None:
                sensor = Sensor(
                    id=s["id"],
                    name=s["name"],
                    location=location,
                    elevation=s["elevation"],
                )
                db.add(sensor)

            # Update latest values
            sensor.latest_temperature = s["temperature"]
            sensor.latest_humidity = s["humidity"]
            sensor.latest_wind_speed = s["wind_speed"]
            sensor.latest_rainfall_1h = s["rainfall_1h"]
            sensor.latest_observed_at = observed_at

            # Insert observation (skip duplicates)
            if observed_at:
                existing = (
                    db.query(Observation)
                    .filter_by(sensor_id=s["id"], observed_at=observed_at)
                    .first()
                )
                if not existing:
                    db.add(
                        Observation(
                            sensor_id=s["id"],
                            temperature=s["temperature"],
                            humidity=s["humidity"],
                            wind_speed=s["wind_speed"],
                            rainfall_1h=s["rainfall_1h"],
                            observed_at=observed_at,
                        )
                    )

        db.commit()
        count = db.query(Sensor).count()
        print(f"Database seeded: {count} sensors")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
