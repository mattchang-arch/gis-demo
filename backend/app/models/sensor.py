from datetime import datetime

from geoalchemy2 import Geometry
from sqlalchemy import (
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


class Sensor(Base):
    __tablename__ = "sensors"

    id = Column(String(10), primary_key=True)
    name = Column(String(50), nullable=False)
    location = Column(Geometry("POINT", srid=4326), nullable=False)
    elevation = Column(Float)

    latest_temperature = Column(Float)
    latest_humidity = Column(Integer)
    latest_wind_speed = Column(Float)
    latest_rainfall_1h = Column(Float)
    latest_observed_at = Column(DateTime(timezone=True))

    observations = relationship("Observation", back_populates="sensor")


class Observation(Base):
    __tablename__ = "observations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sensor_id = Column(String(10), ForeignKey("sensors.id"), nullable=False)
    temperature = Column(Float)
    humidity = Column(Integer)
    wind_speed = Column(Float)
    rainfall_1h = Column(Float)
    observed_at = Column(DateTime(timezone=True), nullable=False)

    sensor = relationship("Sensor", back_populates="observations")

    __table_args__ = (
        UniqueConstraint("sensor_id", "observed_at", name="uq_sensor_observed"),
    )
