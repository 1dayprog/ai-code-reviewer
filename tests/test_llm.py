"""Тесты для заглушки LLM (reviewer/llm.py)."""

import json
from reviewer import llm


def test_stats_reset_and_get():
    llm.call_llm("system", "user", "logic")
    assert llm.get_stats()["calls"] > 0
    
    llm.reset_stats()
    stats = llm.get_stats()
    assert stats["calls"] == 0
    assert stats["tokens"] == 0
    assert stats["cost_usd"] == 0.0


def test_offline_stub_returns_valid_json_for_agents(monkeypatch):
    monkeypatch.delenv("GIGACHAT_CREDENTIALS", raising=False)
    llm.reset_stats()

    text_sec = llm.call_llm("system", "user", "security")
    data_sec = json.loads(text_sec)
    assert isinstance(data_sec, list)
    assert data_sec[0]["type"] == "security"
    assert data_sec[0]["severity"] == "high"
    assert "stub from security" in data_sec[0]["description"]

    text_log = llm.call_llm("system", "user", "logic")
    data_log = json.loads(text_log)
    assert data_log[0]["type"] == "logic"
    assert data_log[0]["severity"] == "medium"

    text_ver = llm.call_llm("system", "user", "verifier")
    assert text_ver == "[]"

    stats = llm.get_stats()
    assert stats["calls"] == 3
    assert stats["tokens"] > 0
    assert stats["cost_usd"] > 0.0
