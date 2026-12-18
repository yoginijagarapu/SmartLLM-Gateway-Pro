from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router
from app.api.usage_routes import router as usage_router
from app.agent.routes import router as agent_router
from app.evaluation.routes import router as evaluation_router
from app.dashboard.routes import router as dashboard_router
from app.monitoring.database import initialize_database
from app.monitoring.provider_health import provider_health_monitor


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_database()
    yield


app = FastAPI(
    title="SmartLLM Gateway Pro",
    description="Intelligent Multi-Provider LLM Gateway",
    version="1.0.0",
    lifespan=lifespan
)


# Register gateway API routes
app.include_router(router)
app.include_router(usage_router)
app.include_router(agent_router)
app.include_router(evaluation_router)
app.include_router(dashboard_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to SmartLLM Gateway Pro!",
        "project": "SmartLLM Gateway Pro",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "SmartLLM Gateway Pro"
    }


@app.get("/health/providers")
def provider_health_check():
    return {
        "providers": provider_health_monitor.get_all_statuses()
    }
