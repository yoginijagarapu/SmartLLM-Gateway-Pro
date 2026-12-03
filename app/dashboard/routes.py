from pathlib import Path
from fastapi.responses import FileResponse
from fastapi import APIRouter

from app.monitoring.database import (
    get_usage_statistics,
    get_usage_records,
    get_provider_performance,
    get_usage_trends,
    get_failure_statistics
)

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)


@router.get("/statistics")
def dashboard_statistics():

    statistics = get_usage_statistics()

    return {
        "dashboard": "SmartLLM Gateway Pro",
        "overall_statistics": statistics["overall"],
        "provider_statistics": statistics["by_provider"]
    }


@router.get("/recent-requests")
def recent_requests():

    records = get_usage_records(limit=10)

    return {
        "total_records": len(records),
        "recent_requests": records
    }
DASHBOARD_HTML = Path(__file__).parent / "index.html"


@router.get("/ui", include_in_schema=False)
def dashboard_ui():
    return FileResponse(DASHBOARD_HTML)

@router.get("/favicon.svg", include_in_schema=False)
def dashboard_favicon():
    return FileResponse(
        Path(__file__).parent / "favicon.svg",
        media_type="image/svg+xml"
    ) 
    
@router.get("/provider-performance")
def provider_performance():
    return {
        "providers": get_provider_performance()
    }

@router.get("/usage-trends")
def usage_trends():
    return {
        "trends": get_usage_trends()
    }
    
@router.get("/failure-statistics")
def failure_statistics():
    return {
        "failure_statistics": get_failure_statistics()
    }