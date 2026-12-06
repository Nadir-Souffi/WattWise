import pytest

from app.api.chat import get_knowledge_base
from app.main import app
from app.services.chat import cited_indexes
from app.services.llm import LLMError
from app.tests.test_bills import VALID_BILL
from app.tests.test_knowledge import make_kb


@pytest.fixture()
def chat_client(client, tmp_path):
    kb = make_kb(tmp_path)                    # tiny knowledge base with the fake embedder
    app.dependency_overrides[get_knowledge_base] = lambda: kb
    return client


def test_cited_indexes_keeps_valid_numbers_only():
    assert cited_indexes("A [2] and B [1] but [9]", 3) == [1, 2]
    assert cited_indexes("No citations here", 3) == []


def test_chat_answers_with_citation(chat_client, monkeypatch):
    captured = {}

    def fake_generate(prompt, system_instruction=None):
        captured["prompt"] = prompt
        return "Air conditioning is the main summer cost [1]."

    monkeypatch.setattr("app.services.chat.generate_text", fake_generate)

    response = chat_client.post("/chat/", json={"question": "How do I cut my summer bill?"})

    assert response.status_code == 200
    data = response.json()
    assert data["answered_from_knowledge_base"] is True
    assert data["sources"][0]["source"] == "a.md"
    assert "Air conditioning" in captured["prompt"]


def test_chat_refuses_off_topic_without_calling_llm(chat_client, monkeypatch):
    def must_not_be_called(prompt, system_instruction=None):
        raise AssertionError("The LLM must not be called when nothing is relevant")

    monkeypatch.setattr("app.services.chat.generate_text", must_not_be_called)

    response = chat_client.post("/chat/", json={"question": "Who won the football match?"})

    data = response.json()
    assert response.status_code == 200
    assert "don't have information" in data["answer"]
    assert data["sources"] == []
    assert data["answered_from_knowledge_base"] is False


def test_chat_refusal_in_french(chat_client):
    response = chat_client.post("/chat/", json={"question": "Qui a gagné le match ?", "language": "fr"})
    assert "Je n'ai pas d'information" in response.json()["answer"]


def test_chat_uses_bill_context(chat_client, monkeypatch):
    captured = {}

    def fake_generate(prompt, system_instruction=None):
        captured["prompt"] = prompt
        return "You would save about 481.2 DA before tax."

    monkeypatch.setattr("app.services.chat.generate_text", fake_generate)
    chat_client.post("/bills/", json=VALID_BILL)

    response = chat_client.post("/chat/", json={"question": "How much would I save by using less?", "bill_id": 1})

    assert response.status_code == 200
    assert "3771.45" in captured["prompt"]
    assert response.json()["answered_from_knowledge_base"] is False


def test_chat_unknown_bill_is_404(chat_client):
    response = chat_client.post("/chat/", json={"question": "Why is my bill high?", "bill_id": 999})
    assert response.status_code == 404


def test_chat_llm_failure_is_502(chat_client, monkeypatch):
    def broken(prompt, system_instruction=None):
        raise LLMError("The AI service is busy, please try again later")

    monkeypatch.setattr("app.services.chat.generate_text", broken)

    response = chat_client.post("/chat/", json={"question": "How do I cut my summer bill?"})

    assert response.status_code == 502

def test_chat_saves_history_per_bill(chat_client, monkeypatch):
    monkeypatch.setattr(
        "app.services.chat.generate_text",
        lambda prompt, system_instruction=None: "Air conditioning is the main summer cost [1].",
    )
    chat_client.post("/bills/", json=VALID_BILL)

    chat_client.post("/chat/", json={"question": "How do I cut my summer bill?", "bill_id": 1})
    chat_client.post("/chat/", json={"question": "How do I cut my summer bill?"})  # general chat

    bill_history = chat_client.get("/chat/history?bill_id=1").json()
    assert [m["role"] for m in bill_history] == ["user", "assistant"]
    assert bill_history[0]["text"] == "How do I cut my summer bill?"
    assert bill_history[1]["sources"][0]["source"] == "a.md"

    assert len(chat_client.get("/chat/history").json()) == 2   # the general conversation is separate


def test_failed_answer_is_not_saved(chat_client, monkeypatch):
    def broken(prompt, system_instruction=None):
        raise LLMError("The AI service is busy, please try again later")

    monkeypatch.setattr("app.services.chat.generate_text", broken)

    chat_client.post("/chat/", json={"question": "How do I cut my summer bill?"})

    assert chat_client.get("/chat/history").json() == []


def test_clear_history_only_affects_one_bill(chat_client, monkeypatch):
    monkeypatch.setattr(
        "app.services.chat.generate_text",
        lambda prompt, system_instruction=None: "Use less air conditioning [1].",
    )
    chat_client.post("/bills/", json=VALID_BILL)
    chat_client.post("/chat/", json={"question": "How do I cut my summer bill?", "bill_id": 1})
    chat_client.post("/chat/", json={"question": "How do I cut my summer bill?"})

    assert chat_client.delete("/chat/history?bill_id=1").status_code == 204

    assert chat_client.get("/chat/history?bill_id=1").json() == []
    assert len(chat_client.get("/chat/history").json()) == 2
def test_chat_rejects_too_short_question(chat_client):
    assert chat_client.post("/chat/", json={"question": "hi"}).status_code == 422