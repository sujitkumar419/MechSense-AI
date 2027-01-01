from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings

from app.api.v1.health import router as health_router
from app.api.v1.machines import router as machines_router
from app.api.v1.machine_health import router as machine_health_router
from app.api.v1.machine_metrics import router as machine_metrics_router
from app.api.v1.predictions import router as predictions_router
from app.api.v1.anomaly_detection import router as anomaly_detection_router
from app.api.v1.sensor_readings import router as sensor_readings_router
from app.api.v1.monitoring import router as monitoring_router
from app.api.v1.knowledge import router as knowledge_router
from app.api.v1.copilot import router as copilot_router
from app.api.v1.agents import router as agents_router

app = FastAPI(
    title="MechSense-AI",
    description="Intelligent Industrial AI Platform",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.frontend_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.include_router(health_router, prefix="/api/v1")
app.include_router(predictions_router, prefix="/api/v1")
app.include_router(anomaly_detection_router, prefix="/api/v1")
app.include_router(machines_router, prefix="/api/v1")
app.include_router(sensor_readings_router, prefix="/api/v1")
app.include_router(machine_health_router, prefix="/api/v1")
app.include_router(machine_metrics_router, prefix="/api/v1")
app.include_router(monitoring_router, prefix="/api/v1")
app.include_router(knowledge_router, prefix="/api/v1")
app.include_router(copilot_router, prefix="/api/v1")
app.include_router(agents_router, prefix="/api/v1")

from app.api.v1.auth import router as auth_router
app.include_router(auth_router, prefix="/api/v1")
