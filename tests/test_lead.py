"""Тесты склейки замечаний (lead_reviewer)."""

from reviewer.lead import lead_reviewer


def make(line=1, type_="logic", severity="low", agent="logic", **extra):
    item = {"line": line, "type": type_, "severity": severity,
            "description": "Тестовое замечание.", "agent": agent}
    item.update(extra)
    return item


def test_duplicate_keeps_highest_severity():
    result = lead_reviewer([make(severity="low"), make(severity="high"), make(severity="medium")])
    assert len(result["findings"]) == 1
    assert result["findings"][0]["severity"] == "high"


def test_equal_severity_keeps_first():
    first = make(severity="medium", description="Первое.")
    second = make(severity="medium", description="Второе.")
    assert lead_reviewer([first, second])["findings"][0]["description"] == "Первое."


def test_agents_joined_with_plus():
    items = [make(agent="logic"), make(agent="universal"), make(agent="logic")]
    assert lead_reviewer(items)["findings"][0]["agent"] == "logic+universal"


def test_verified_rules():
    all_true = lead_reviewer([make(verified=True), make(verified=True)])
    assert all_true["findings"][0]["verified"] is True
    one_false = lead_reviewer([make(verified=True), make(verified=False)])
    assert one_false["findings"][0]["verified"] is False
    one_missing = lead_reviewer([make(verified=True), make()])
    assert one_missing["findings"][0]["verified"] is False
    none = lead_reviewer([make(), make()])
    assert "verified" not in none["findings"][0]


def test_different_type_is_not_duplicate():
    result = lead_reviewer([make(type_="logic"), make(type_="security")])
    assert len(result["findings"]) == 2


def test_sorting():
    items = [make(line=5, severity="low"), make(line=9, severity="high"),
             make(line=2, severity="medium"), make(line=1, severity="high")]
    order = [(f["severity"], f["line"]) for f in lead_reviewer(items)["findings"]]
    assert order == [("high", 1), ("high", 9), ("medium", 2), ("low", 5)]


def test_verdict():
    assert lead_reviewer([make(severity="medium")])["verdict"] == "Changes Requested"
    assert lead_reviewer([make(severity="high")])["verdict"] == "Changes Requested"
    assert lead_reviewer([make(severity="low")])["verdict"] == "LGTM"
    assert lead_reviewer([]) == {"verdict": "LGTM", "findings": []}


def test_garbage_dropped():
    result = lead_reviewer([make(), "мусор", {"line": 0}, None])
    assert len(result["findings"]) == 1
    assert lead_reviewer("не список") == {"verdict": "LGTM", "findings": []}

def test_verified_all_false_and_mixed():
    all_false = lead_reviewer([make(verified=False), make(verified=False)])
    assert all_false["findings"][0]["verified"] is False

    mixed = lead_reviewer([make(verified=False), make()])
    assert mixed["findings"][0]["verified"] is False


def test_sorting_by_type_when_severity_and_line_equal():
    items = [
        make(line=5, type_="security", severity="high"),
        make(line=5, type_="logic", severity="high")
    ]
    findings = lead_reviewer(items)["findings"]
    assert len(findings) == 2
    assert findings[0]["type"] == "logic"
    assert findings[1]["type"] == "security"
