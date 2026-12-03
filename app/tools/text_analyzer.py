
import re


def analyze_text(text: str):

    """
    Analyze text and return basic statistics.
    """

    if not isinstance(text, str):
        return {
            "success": False,
            "error": "Input must be a string."
        }

    if not text.strip():
        return {
            "success": False,
            "error": "Text cannot be empty."
        }

    # Count words.
    words = re.findall(r"\b[\w']+\b", text)

    # Count characters, including spaces.
    character_count = len(text)

    # Count sentences ending with ., ! or ?
    sentences = re.findall(
        r"[.!?]+(?=\s|$)",
        text.strip()
    )

    # Count non-empty paragraphs.
    paragraphs = [
        paragraph
        for paragraph in text.split("\n")
        if paragraph.strip()
    ]

    return {
        "success": True,
        "word_count": len(words),
        "character_count": character_count,
        "sentence_count": len(sentences),
        "paragraph_count": len(paragraphs)
    }
