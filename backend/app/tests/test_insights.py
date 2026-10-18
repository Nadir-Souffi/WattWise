from app.services.llm import LLMError
from app.tests.test_bills import VALID_BILL


def test_insight_returns_explanation_and_analytics(client, monkeypatch):
    captured = {}

    def fake_generate(prompt, system_instruction=None):
        captured["prompt"] = prompt
        captured["system"] = system_instruction
        return "Your bill is high because of tranche 3."

    monkeypatch.setattr("app.services.insights.generate_text", fake_generate)
    client.post("/bills/", json=VALID_BILL)

    response = client.get("/insights/1?language=fr")

    assert response.status_code == 200
    data = response.json()
    assert data["explanation"] == "Your bill is high because of tranche 3."
    assert data["analytics"]["marginal_price_per_kwh"] == 4.812
    assert "French" in captured["prompt"]
    assert "3771.45" in captured["prompt"]
    assert "Never calculate" in captured["system"]


def test_insight_llm_failure_is_502(client, monkeypatch):
    def broken(prompt, system_instruction=None):
        raise LLMError("The AI service is busy, please try again later")

    monkeypatch.setattr("app.services.insights.generate_text", broken)
    client.post("/bills/", json=VALID_BILL)

    response = client.get("/insights/1")

    assert response.status_code == 502
    assert "busy" in response.json()["detail"]


def test_insight_rejects_unknown_language(client):
    client.post("/bills/", json=VALID_BILL)
    assert client.get("/insights/1?language=xx").status_code == 422

def test_insight_is_cached(client, monkeypatch):
    calls = []

    def fake_generate(prompt, system_instruction=None):
        calls.append(prompt)
        return "Cached explanation."

    monkeypatch.setattr("app.services.insights.generate_text", fake_generate)
    client.post("/bills/", json=VALID_BILL)

    first = client.get("/insights/1")
    second = client.get("/insights/1")
    assert first.json()["explanation"] == second.json()["explanation"]
    assert len(calls) == 1                 # the second call came from the cache

    client.get("/insights/1?language=fr")
    assert len(calls) == 2                 # another language needs a new explanation

def test_insight_unknown_bill_is_404(client):
    assert client.get("/insights/999").status_code == 404