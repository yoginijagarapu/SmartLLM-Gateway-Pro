
class CostCalculator:

    # Example prices per 1 million tokens, in USD.
    # Replace these with verified provider/model prices
    # before using the estimates in production.

    PRICING = {
        "groq": {
            "openai/gpt-oss-120b": {
                "input": 0.15,
                "output": 0.75
            }
        },
        "openai": {
            "gpt-4o-mini": {
                "input": 0.15,
                "output": 0.60
            }
        }
    }

    @classmethod
    def calculate_cost(
        cls,
        provider: str,
        model: str,
        input_tokens: int,
        output_tokens: int
    ) -> float:

        provider = provider.lower()

        pricing = cls.PRICING.get(provider, {}).get(model)

        if pricing is None:
            raise ValueError(
                f"Pricing not configured for {provider}/{model}"
            )

        input_cost = (
            input_tokens / 1_000_000
        ) * pricing["input"]

        output_cost = (
            output_tokens / 1_000_000
        ) * pricing["output"]

        return round(input_cost + output_cost, 10)
    
    @classmethod
    def estimate_request_cost(
        cls,
        provider: str,
        model: str,
        messages: list,
        max_tokens: int
    ) -> float:

        # Estimate input tokens using approximately 4 characters per token.
        input_text = " ".join(
            message.content for message in messages
        )

        estimated_input_tokens = max(
            1,
            (len(input_text) + 3) // 4
        )

        # Use the requested maximum output tokens.
        estimated_output_tokens = max_tokens

        return cls.calculate_cost(
            provider=provider,
            model=model,
            input_tokens=estimated_input_tokens,
            output_tokens=estimated_output_tokens
        )
