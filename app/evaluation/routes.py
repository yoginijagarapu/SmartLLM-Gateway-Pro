
import json
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.evaluation.evaluator import response_evaluator
from app.evaluation.benchmark import provider_benchmark
from app.evaluation.report import evaluation_report
from app.evaluation.runner import evaluation_runner
from app.evaluation.report_storage import report_storage


router = APIRouter(
    prefix="/v1/evaluation",
    tags=["AI Evaluation"]
)


DATASET_PATH = (
    Path(__file__).resolve().parents[2]
    / "evaluation_data"
    / "test_dataset.json"
)


class EvaluationRequest(BaseModel):
    response: str = Field(min_length=1)
    expected_keywords: list[str] = Field(min_length=1)


class BenchmarkRequest(BaseModel):
    question: str = Field(min_length=1, max_length=2000)


@router.post("/evaluate")
def evaluate_response(request: EvaluationRequest):
    try:
        return response_evaluator.evaluate(
            request.response,
            request.expected_keywords
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/benchmark")
async def benchmark_providers(request: BenchmarkRequest):
    try:
        return await provider_benchmark.compare_providers(
            request.question
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.get("/dataset")
def get_evaluation_dataset():
    try:
        with open(DATASET_PATH, "r", encoding="utf-8") as file:
            dataset = json.load(file)

        return {
            "total_cases": len(dataset),
            "dataset": dataset
        }

    except FileNotFoundError:
        raise HTTPException(
            status_code=404,
            detail="Evaluation dataset file was not found."
        )

    except json.JSONDecodeError:
        raise HTTPException(
            status_code=500,
            detail="Evaluation dataset contains invalid JSON."
        )


@router.post("/report")
def generate_evaluation_report(
    evaluation_results: list[dict],
    benchmark_results: list[dict]
):
    try:
        return evaluation_report.generate_report(
            evaluation_results,
            benchmark_results
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@router.post("/run")
async def run_automated_evaluation(provider: str = "groq"):
    try:
        results = await evaluation_runner.run_evaluation(provider)
        return results

    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc))

    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Evaluation failed: {str(exc)}"
        )


@router.get("/saved-reports")
def get_saved_evaluation_reports():
    try:
        reports = report_storage.get_saved_reports()

        return {
            "total_reports": len(reports),
            "reports": reports
        }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to retrieve reports: {str(exc)}"
        )
        
        
