"""Тесты конвейера: нумерация, режимы, защита от сбоев агентов."""

import pytest

from reviewer import agents
from reviewer.pipeline import add_line_numbers, main, review

CODE = "x = 1\ny = x / 0\n"
REPORT_KEYS = {"mode", "verdict", "findings", "stats", "errors"}
STATS_KEYS = {"calls", "tokens", "cost_usd", "seconds"}


def test_line_numbers():
    assert add_line_numbers("a\nb") == "1: a\n2: b"
    assert add_line_numbers("") == ""
    assert add_line_numbers("a\n\nb") == "1: a\n2: \n3: b"


@pytest.mark.parametrize("mode", ["single", "multi", "full"])
def test_report_keys(mode):
    report = review(CODE, mode)
    assert set(report) == REPORT_KEYS
    assert set(report["stats"]) == STATS_KEYS
    assert report["mode"] == mode
    assert report["errors"] == []
    assert report["verdict"] == "Changes Requested"


def test_multi_has_both_types_and_logic_merged():
    findings = review(CODE, "multi")["findings"]
    assert {f["type"] for f in findings} == {"security", "logic"}
    logic = [f for f in findings if f["type"] == "logic"]
    assert len(logic) == 1
    assert logic[0]["severity"] == "medium"


def test_full_findings_verified():
    findings = review(CODE, "full")["findings"]
    assert findings
    assert all(f["verified"] is True for f in findings)


def test_unknown_mode():
    with pytest.raises(ValueError):
        review(CODE, "turbo")


def test_empty_code(monkeypatch):
    def must_not_be_called(*args):
        raise AssertionError("агент не должен вызываться")
    monkeypatch.setattr(agents, "security_agent", must_not_be_called)
    report = review("  \n ", "full")
    assert report["verdict"] == "LGTM"
    assert report["findings"] == []
    assert report["errors"] == []


def test_security_agent_crash(monkeypatch):
    def broken(numbered_code):
        raise RuntimeError("сеть упала")
    monkeypatch.setattr(agents, "security_agent", broken)
    report = review(CODE, "multi")
    assert any(e.startswith("security_agent: RuntimeError: сеть упала") for e in report["errors"])
    assert [f["type"] for f in report["findings"]] == ["logic"]


@pytest.mark.parametrize("answer", [
    "это не список",
    [{"line": 0, "type": "security"}, "мусор",
     {"line": 2, "type": "security", "severity": "high", "description": "Настоящее."}],
])
def test_security_agent_garbage(monkeypatch, answer):
    monkeypatch.setattr(agents, "security_agent", lambda numbered_code: answer)
    report = review(CODE, "multi")
    assert any(e.startswith("security_agent:") for e in report["errors"])
    for f in report["findings"]:
        assert isinstance(f["line"], int) and f["line"] >= 1
    if isinstance(answer, list):
        kept = [f for f in report["findings"] if f["line"] == 2]
        assert kept[0]["agent"] == "security"


def test_verifier_crash(monkeypatch):
    def broken(numbered_code, findings):
        raise ValueError("плохой ответ")
    monkeypatch.setattr(agents, "verifier_agent", broken)
    report = review(CODE, "full")
    assert any(e.startswith("verifier_agent:") for e in report["errors"])
    assert len(report["findings"]) == 2
    assert all(f["verified"] is False for f in report["findings"])


def test_verifier_empty_list_rejects_all(monkeypatch):
    monkeypatch.setattr(agents, "verifier_agent", lambda code, findings: [])
    report = review(CODE, "full")
    assert report["findings"] == []
    assert report["verdict"] == "LGTM"


def test_cli_unknown_mode_and_missing_file(capsys):
    assert main(["-", "--mode", "turbo"]) != 0
    assert main(["нет_такого_файла.py"]) != 0
    assert "Ошибка" in capsys.readouterr().err

def test_both_agents_crash_and_dropped_count(monkeypatch):
    def broken_agent(numbered_code):
        raise RuntimeError("Сбой сети")
    
    monkeypatch.setattr(agents, "security_agent", broken_agent)
    monkeypatch.setattr(agents, "logic_agent", broken_agent)
    
    report = review(CODE, "multi")
    assert len(report["errors"]) == 2
    assert report["verdict"] == "LGTM"
    
    fake_findings = [
        {"line": 1, "type": "security", "severity": "high", "description": "ok"},
        "это не словарь",
        {"line": 0, "type": "security", "severity": "high", "description": "битая строка"}
    ]
    monkeypatch.setattr(agents, "security_agent", lambda code: fake_findings)
    monkeypatch.setattr(agents, "logic_agent", lambda code: []) 
    
    report = review(CODE, "multi")
    
    assert any("отброшено 2 некорректных замечаний" in e for e in report["errors"])
    assert len(report["findings"]) == 1
