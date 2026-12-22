"""Тесты датасета examples/samples.py."""

import ast

from examples.samples import SAMPLES


def test_samples_count():
    assert 25 <= len(SAMPLES) <= 30


def test_samples_unique_ids():
    ids = [s["id"] for s in SAMPLES]
    assert len(ids) == len(set(ids))


def test_samples_all_parse():
    for s in SAMPLES:
        ast.parse(s["code"])


def test_samples_structure():
    for s in SAMPLES:
        assert set(s) >= {"id", "code", "expected_verdict", "expected_findings"}
        assert s["expected_verdict"] in ("LGTM", "Changes Requested")
        assert isinstance(s["expected_findings"], list)
        for f in s["expected_findings"]:
            assert f["line"] >= 1
            assert f["type"] in ("security", "logic")
            assert f["severity"] in ("high", "medium", "low")
