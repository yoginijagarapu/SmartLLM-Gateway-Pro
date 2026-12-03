import json
from datetime import datetime, timezone
from pathlib import Path


REPORT_DIRECTORY = (
    Path(__file__).resolve().parents[2]
    / "evaluation_reports"
)


class ReportStorage:

    def __init__(self):
        REPORT_DIRECTORY.mkdir(
            parents=True,
            exist_ok=True
        )

    def save_report(self, report: dict):

        if not isinstance(report, dict):
            raise ValueError("Report must be a dictionary.")

        timestamp = datetime.now(
            timezone.utc
        ).strftime("%Y%m%d_%H%M%S_%f")

        filename = f"evaluation_report_{timestamp}.json"

        file_path = REPORT_DIRECTORY / filename

        with open(file_path, "w", encoding="utf-8") as file:
            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

        return {
            "success": True,
            "filename": filename,
            "file_path": str(file_path)
        }
        
    def read_report(self, filename: str):

        if (
            not filename.startswith("evaluation_report_")
            or not filename.endswith(".json")
            or Path(filename).name != filename
        ):
            raise ValueError("Invalid report filename.")

        file_path = REPORT_DIRECTORY / filename

        if not file_path.is_file():
            raise FileNotFoundError("Evaluation report not found.")

        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)
    def get_saved_reports(self):

        REPORT_DIRECTORY.mkdir(
            parents=True,
            exist_ok=True
        )

        report_files = sorted(
            REPORT_DIRECTORY.glob("evaluation_report_*.json"),
            reverse=True
        )

        return [
            {
                "filename": file.name,
                "file_path": str(file)
            }
            for file in report_files
        ]


report_storage = ReportStorage()
