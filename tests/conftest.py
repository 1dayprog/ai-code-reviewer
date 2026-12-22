"""Тесты всегда идут через оффлайн-заглушку LLM, даже если в .env есть ключ."""
import pytest


@pytest.fixture(autouse=True)
def offline_llm(monkeypatch):
    monkeypatch.delenv("GIGACHAT_CREDENTIALS", raising=False)
