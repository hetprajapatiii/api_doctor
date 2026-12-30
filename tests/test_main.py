from fastapi.testclient import TestClient
from app import main

async def fake_check_api(url):

    return {"url": url, "status": "http_error", "status_code": 500, "error": None}

def fake_explanation(result):
    explanation = "fake explanation"
    return explanation

def test_explain_endpoint(monkeypatch):

    monkeypatch.setattr(main,"check_api", fake_check_api)
    monkeypatch.setattr(main,"explain", fake_explanation)

    client = TestClient(main.app)
    response = client.get("/explain?url=https://examplt.com")

    assert response.status_code == 200
    assert response.json()["explanation"] == "fake explanation"

def test_health():
    client = TestClient(main.app)
    response = client.get("/health")
    assert response.json() == {"status": "healthy"}
