from app.monitoring.cost_calculator import CostCalculator
from app.schemas import Message

small_request = [
    Message(role="user", content="What is AI?")
]

large_request = [
    Message(
        role="user",
        content="Explain artificial intelligence, machine learning, "
                "deep learning, neural networks and their applications."
    )
]

small_cost = CostCalculator.estimate_request_cost(
    "groq",
    "openai/gpt-oss-120b",
    small_request,
    100
)

large_cost = CostCalculator.estimate_request_cost(
    "groq",
    "openai/gpt-oss-120b",
    large_request,
    500
)

print("Small request cost:", small_cost)
print("Large request cost:", large_cost)

print("Cost optimization check:", large_cost > small_cost)