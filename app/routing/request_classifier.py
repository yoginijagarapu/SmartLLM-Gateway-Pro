
class RequestClassifier:
    """
    Classifies incoming LLM requests by task type.
    """

    CODING_KEYWORDS = [
        "code", "python", "java", "javascript",
        "program", "debug", "error", "function",
        "algorithm", "api", "database", "sql"
    ]

    REASONING_KEYWORDS = [
        "analyze", "analyse", "reasoning",
        "mathematical", "calculate", "prove",
        "compare", "evaluate", "complex",
        "step by step", "logical", "optimization"
    ]

    SIMPLE_KEYWORDS = [
        "hello", "hi", "hey", "thanks",
        "thank you", "what is", "define",
        "meaning", "explain briefly"
    ]

    def classify(self, messages: list) -> str:
        """
        Return a category based on the latest user message.
        """

        user_messages = [
            message.content.lower()
            for message in messages
            if message.role == "user"
        ]

        if not user_messages:
            return "general"

        text = user_messages[-1]

        if any(
            keyword in text
            for keyword in self.CODING_KEYWORDS
        ):
            return "coding"

        if any(
            keyword in text
            for keyword in self.REASONING_KEYWORDS
        ):
            return "reasoning"

        if any(
            keyword in text
            for keyword in self.SIMPLE_KEYWORDS
        ):
            return "simple"

        return "general"


request_classifier = RequestClassifier()
