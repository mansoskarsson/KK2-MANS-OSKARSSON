from types import SimpleNamespace

import pandas as pd
from fastapi.testclient import TestClient

from app import data
from app.main import app


client = TestClient(app)


def setup_function():
    data.dataset = None


def test_upload_rejects_non_csv_file():
    response = client.post(
        "/data/upload",
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "File must be a CSV"}


def test_data_stats_returns_404_when_dataset_missing():
    response = client.get("/data/stats")

    assert response.status_code == 404
    assert response.json() == {"detail": "No dataset uploaded"}


def test_ai_ask_returns_400_for_empty_question():
    response = client.post("/ai/ask", json={"question": "   "})

    assert response.status_code == 400
    assert response.json() == {"detail": "Question cannot be empty"}


def test_ai_ask_returns_404_when_dataset_missing():
    response = client.post("/ai/ask", json={"question": "Vilken stad ar varmast?"})

    assert response.status_code == 404
    assert response.json() == {
        "detail": "No dataset uploaded. Upload a CSV before asking questions."
    }


def test_ai_ask_returns_500_when_model_fails(monkeypatch):
    data.save_dataset(pd.DataFrame({"city": ["Malmo"], "temp_c": [8.3]}))

    def fake_invoke(_input):
        raise RuntimeError("boom")

    monkeypatch.setattr("app.main.ask_chain.invoke", fake_invoke)

    response = client.post("/ai/ask", json={"question": "Vilken stad ar varmast?"})

    assert response.status_code == 500
    assert response.json() == {"detail": "Model failed to generate answer: boom"}


def test_ai_ask_returns_answer_when_chain_succeeds(monkeypatch):
    data.save_dataset(pd.DataFrame({"city": ["Malmo"], "temp_c": [8.3]}))

    def fake_invoke(_input):
        return SimpleNamespace(answer="Malmo har hogst medeltemperatur.")

    monkeypatch.setattr("app.main.ask_chain.invoke", fake_invoke)

    response = client.post("/ai/ask", json={"question": "Vilken stad ar varmast?"})

    assert response.status_code == 200
    assert response.json() == {
        "question": "Vilken stad ar varmast?",
        "answer": "Malmo har hogst medeltemperatur.",
        "model": "HuggingFaceTB/SmolLM2-135M-Instruct",
    }
