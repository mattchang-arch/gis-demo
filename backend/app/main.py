import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import Base, engine
from app.routers import sensors

Base.metadata.create_all(bind=engine)

app = FastAPI(title="GIS Demo API", version="0.1.0")

cors_origins = os.environ.get("CORS_ORIGINS", "http://localhost:9000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(sensors.router, prefix="/api")


@app.get("/api/health")
def health():
    return {"status": "ok"}
