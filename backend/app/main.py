from fastapi import FastAPI

from app.api.v1.health import router as health_router
from app.api.v1.machines import router as machines_router
from app.api.v1.machine_health import router as machine_health_router
from app.api.v1.machine_metrics import router as machine_metrics_router
from app.api.v1.predictions import router as predictions_router
from app.api.v1.anomaly_detection import router as anomaly_detection_router
from app.api.v1.sensor_readings import router as sensor_readings_router
from app.api.v1.monitoring import router as monitoring_router

app = FastAPI(
    title="MechSense-AI",
    description="Intelligent Industrial AI Platform",
    version="0.1.0",
)

app.include_router(health_router, prefix="/api/v1")
app.include_router(predictions_router, prefix="/api/v1")
app.include_router(anomaly_detection_router, prefix="/api/v1")
app.include_router(machines_router, prefix="/api/v1")
app.include_router(sensor_readings_router, prefix="/api/v1")
app.include_router(machine_health_router, prefix="/api/v1")
app.include_router(machine_metrics_router, prefix="/api/v1")
app.include_router(monitoring_router, prefix="/api/v1")