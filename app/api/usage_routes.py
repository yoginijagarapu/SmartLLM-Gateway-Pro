from fastapi import APIRouter, Query

from app.monitoring.database import (
    get_usage_records,
    get_usage_statistics
)

router = APIRouter(
    prefix="/v1/usage",
    tags=["Usage Monitoring"]
)


@router.get("/history")
def usage_history(
    limit: int = Query(default=100, ge=1, le=1000)
):
    records = get_usage_records(limit)

    return {
        "total_records": len(records),
        "records": records
    }


@router.get("/statistics")
def usage_statistics():

    statistics = get_usage_statistics()

    return statistics
