
import re
import unicodedata


class ResponseEvaluator:

    def normalize_text(self, text: str) -> str:
        """
        Normalize text for reliable keyword matching.
        Handles Unicode spaces, Markdown formatting, and casing.
        """

        text = unicodedata.normalize("NFKC", text)
        text = re.sub(r"[*_`#]", "", text)
        text = " ".join(text.split())

        return text.casefold()

    def evaluate(self, actual_response: str, expected_keywords: list[str]):
        """
        Evaluate an LLM response using normalized keyword matching.
        """

        if not isinstance(actual_response, str):
            raise ValueError("Actual response must be a string.")

        if not isinstance(expected_keywords, list):
            raise ValueError("Expected keywords must be a list.")

        if not expected_keywords:
            raise ValueError("Expected keywords cannot be empty.")

        normalized_response = self.normalize_text(actual_response)

        matched_keywords = [
            keyword
            for keyword in expected_keywords
            if isinstance(keyword, str)
            and keyword.strip()
            and self.normalize_text(keyword) in normalized_response
        ]

        score = (
            len(matched_keywords) / len(expected_keywords)
        ) * 100

        return {
            "score": round(score, 2),
            "matched_keywords": matched_keywords,
            "total_keywords": len(expected_keywords),
            "passed": score == 100
        }


# Create a shared evaluator.
response_evaluator = ResponseEvaluator()
