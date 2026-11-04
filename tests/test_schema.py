"""Тесты контракта данных."""

from reviewer.schema import clean_findings, is_valid_finding


def make(**changes):
    """Валидное замечание с возможностью заменить поля."""
    item = {"line": 3, "type": "logic", "severity": "low", "description": "Ошибка."}
    item.update(changes)
    return item


def test_valid_finding_passes():
    assert is_valid_finding(make())
    assert is_valid_finding(make(extra="лишний ключ", agent="logic"))


def test_invalid_findings_fail():
    assert not is_valid_finding(make(line=True))
    assert not is_valid_finding(make(line=0))
    assert not is_valid_finding(make(line="3"))
    assert not is_valid_finding(make(type="style"))
    assert not is_valid_finding(make(severity="critical"))
    assert not is_valid_finding(make(description="   "))
    assert not is_valid_finding(make(description=None))
    assert not is_valid_finding("не словарь")
    assert not is_valid_finding(None)


def test_clean_findings_not_list():
    assert clean_findings("строка") == ([], 1)
    assert clean_findings(None) == ([], 1)


def test_clean_findings_counts_and_copies():
    good = make()
    items = [good, make(line=0), 42]
    result, dropped = clean_findings(items)
    assert dropped == 2
    assert result == [good]
    result[0]["line"] = 100
    assert good["line"] == 3
    assert len(items) == 3
