
from fastapi.testclient import TestClient
from app.main import app
from app.schemas import ChatResponse

client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_chat_completions(monkeypatch):

    async def mock_process_chat(request):
        return ChatResponse(
            message="Test response from mock provider",
            model="default",
            provider="mock"
        )

    monkeypatch.setattr(
        "app.api.routes.process_chat",
        mock_process_chat
    )

    response = client.post(
        "/v1/chat/completions",
        json={
            "provider": "groq",
            "model": "default",
            "messages": [
                {
                    "role": "user",
                    "content": "Hello, SmartLLM Gateway!"
                }
            ],
            "temperature": 0.7,
            "max_tokens": 100
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["message"] == "Test response from mock provider"
    assert data["model"] == "default"
    assert data["provider"] == "mock"

    assert data["request_id"] is None
    assert data["input_tokens"] == 0
    assert data["output_tokens"] == 0
    assert data["total_tokens"] == 0
    assert data["estimated_cost"] == 0.0
