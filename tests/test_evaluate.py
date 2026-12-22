"""Тесты evaluate.py: метрики, деление на ноль, моки review."""

import pytest

from reviewer import evaluate as ev


def test_precision_recall_normal():
    p, r = ev.precision_recall(2, 1, 1)
    assert p == pytest.approx(2 / 3)
    assert r == pytest.approx(2 / 3)


def test_precision_recall_zero_denominator():
    assert ev.precision_recall(0, 0, 0) == (0.0, 0.0)
    assert ev.precision_recall(0, 2, 3) == (0.0, 0.0)
    assert ev.precision_recall(3, 0, 0) == (1.0, 1.0)


def test_match_findings_tp_fp_fn():
    pred = [
        {"line": 1, "type": "security"},
        {"line": 2, "type": "logic"},
        {"line": 9, "type": "logic"},
    ]
    exp = [
        {"line": 1, "type": "security"},
        {"line": 3, "type": "security"},
    ]
    m = ev.match_findings(pred, exp)
    assert m == {"tp": 1, "fp": 2, "fn": 1}


def test_evaluate_with_mocked_review(monkeypatch):
    def fake_review(code, mode="full"):
        return {
            "mode": mode,
            "verdict": "Changes Requested",
            "findings": [{"line": 1, "type": "security"}],
            "stats": {"calls": 1, "tokens": 10, "cost_usd": 0.0, "seconds": 0.5},
            "errors": [],
        }

    monkeypatch.setattr(ev, "review", fake_review)

    samples = [
        {
            "id": "t1",
            "code": "x = 1",
            "expected_verdict": "Changes Requested",
            "expected_findings": [{"line": 1, "type": "security"}],
        },
        {
            "id": "t2",
            "code": "y = 2",
            "expected_verdict": "LGTM",
            "expected_findings": [],
        },
    ]

    result = ev.evaluate(samples, mode="full")
    assert result["samples"] == 2
    # мок отвечает находкой и на чистый пример t2, поэтому там ложное срабатывание
    assert result["tp"] == 1
    assert result["fp"] == 1
    assert result["fn"] == 0
    assert result["precision"] == 0.5
    assert result["recall"] == 1.0
    assert result["samples_with_errors"] == 0
    assert result["verdict_accuracy"] == 0.5
    assert result["total_tokens"] == 20
    assert result["avg_tokens"] == 10.0
    assert result["total_seconds"] == 1.0
    assert result["avg_seconds"] == 0.5
    assert len(result["per_sample"]) == 2


def test_match_findings_line_tolerance():
    exp = [{"line": 5, "type": "logic"}]
    assert ev.match_findings([{"line": 6, "type": "logic"}], exp) == {"tp": 1, "fp": 0, "fn": 0}
    assert ev.match_findings([{"line": 7, "type": "logic"}], exp) == {"tp": 1, "fp": 0, "fn": 0}
    assert ev.match_findings([{"line": 8, "type": "logic"}], exp) == {"tp": 0, "fp": 1, "fn": 1}
    assert ev.match_findings([{"line": 5, "type": "security"}], exp) == {"tp": 0, "fp": 1, "fn": 1}


def test_match_findings_one_to_one():
    pred = [{"line": 5, "type": "logic"}]
    exp = [{"line": 5, "type": "logic"}, {"line": 6, "type": "logic"}]
    assert ev.match_findings(pred, exp) == {"tp": 1, "fp": 0, "fn": 1}
