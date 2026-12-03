import json
import time
from pathlib import Path

from app.core.provider_manager import provider_manager
from app.schemas import ChatRequest, Message
from app.evaluation.evaluator import response_evaluator
from app.evaluation.report import evaluation_report
from app.evaluation.report_storage import report_storage


DATASET_PATH = (
    Path(__file__).resolve().parents[2]
    / "evaluation_data"
    / "test_dataset.json"
)


class EvaluationRunner:

    async def run_evaluation(self, provider_name="groq"):
        """Run all evaluation questions using one provider."""

        if not DATASET_PATH.exists():
            raise FileNotFoundError(
                "Evaluation dataset file was not found."
            )

        with open(DATASET_PATH, "r", encoding="utf-8") as file:
            dataset = json.load(file)

        if not isinstance(dataset, list) or not dataset:
            raise ValueError("Evaluation dataset is empty or invalid.")

        provider = provider_manager.get_provider(provider_name)

        results = []

        for test_case in dataset:

            question = test_case["question"]
            expected_keywords = test_case["keywords"]

            request = ChatRequest(
                model="default",
                provider=provider_name,
                routing_mode="manual",
                messages=[
                    Message(
                        role="user",
                        content=question
                    )
                ]
            )

            start_time = time.perf_counter()

            try:
                response = await provider.generate(request)

                latency = time.perf_counter() - start_time

                evaluation = response_evaluator.evaluate(
                    response.message,
                    expected_keywords
                )

                results.append({
                    "test_id": test_case["id"],
                    "category": test_case["category"],
                    "question": question,
                    "expected_answer": test_case["expected_answer"],
                    "actual_answer": response.message,
                    "score": evaluation["score"],
                    "passed": evaluation["passed"],
                    "matched_keywords": evaluation["matched_keywords"],
                    "latency_seconds": round(latency, 4)
                })

            except Exception as exc:

                latency = time.perf_counter() - start_time

                results.append({
                    "test_id": test_case["id"],
                    "category": test_case["category"],
                    "question": question,
                    "score": 0,
                    "passed": False,
                    "error": str(exc),
                    "latency_seconds": round(latency, 4)
                })

        detailed_report = (
            evaluation_report.generate_detailed_report(results)
        )

        final_report = {
            "provider": provider_name,
            **detailed_report
        }
        
        saved_report = report_storage.save_report(final_report)

        final_report["saved_report"] = saved_report

        return final_report

evaluation_runner = EvaluationRunner()
