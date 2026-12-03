

from collections import defaultdict


class EvaluationReport:

    def generate_report(self, evaluation_results, benchmark_results):
        if not isinstance(evaluation_results, list):
            raise ValueError("Evaluation results must be a list.")

        if not isinstance(benchmark_results, list):
            raise ValueError("Benchmark results must be a list.")

        total_tests = len(evaluation_results)

        passed_tests = sum(
            1 for result in evaluation_results
            if result.get("passed") is True
        )

        failed_tests = total_tests - passed_tests

        average_score = (
            sum(result.get("score", 0) for result in evaluation_results)
            / total_tests
            if total_tests else 0
        )

        successful_providers = sum(
            1 for result in benchmark_results
            if result.get("success") is True
        )

        average_latency = (
            sum(
                result.get("latency_seconds", 0)
                for result in benchmark_results
            ) / len(benchmark_results)
            if benchmark_results else 0
        )

        return {
            "total_tests": total_tests,
            "passed_tests": passed_tests,
            "failed_tests": failed_tests,
            "average_score": round(average_score, 2),
            "total_providers": len(benchmark_results),
            "successful_providers": successful_providers,
            "failed_providers": len(benchmark_results) - successful_providers,
            "average_latency_seconds": round(average_latency, 4)
        }

    def generate_detailed_report(self, results):
        if not isinstance(results, list):
            raise ValueError("Results must be a list.")

        total_cases = len(results)

        if total_cases == 0:
            raise ValueError("No evaluation results provided.")

        passed_cases = sum(
            1 for result in results
            if result.get("passed") is True
        )

        category_scores = defaultdict(list)

        for result in results:
            category = result.get("category", "uncategorized")
            category_scores[category].append(
                result.get("score", 0)
            )

        category_summary = {}

        for category, scores in category_scores.items():
            category_summary[category] = {
                "total_cases": len(scores),
                "average_score": round(
                    sum(scores) / len(scores), 2
                )
            }

        average_latency = sum(
            result.get("latency_seconds", 0)
            for result in results
        ) / total_cases

        return {
            "total_cases": total_cases,
            "passed_cases": passed_cases,
            "failed_cases": total_cases - passed_cases,
            "average_score": round(
                sum(result.get("score", 0) for result in results)
                / total_cases,
                2
            ),
            "average_latency_seconds": round(average_latency, 4),
            "category_summary": category_summary,
            "results": results
        }


evaluation_report = EvaluationReport()
