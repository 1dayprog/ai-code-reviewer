"""Контракт данных: допустимые значения полей и проверка замечаний.

Замечание (finding) это словарь:
    line        int   номер строки, начиная с 1
    type        str   "security" или "logic"
    severity    str   "high", "medium" или "low"
    description str   одно предложение по-русски, не пустое
    agent       str   имя агента (на валидность не влияет)
    verified    bool  необязательное поле, ставит Verifier
"""

import json

TYPES = ("security", "logic")
SEVERITIES = ("high", "medium", "low")
SEVERITY_ORDER = {"high": 0, "medium": 1, "low": 2}
MODES = ("single", "multi", "full")
VERDICT_OK = "LGTM"
VERDICT_FIX = "Changes Requested"


def is_valid_finding(item) -> bool:
    """Проверяет, что item соответствует контракту замечания."""
    if not isinstance(item, dict):
        return False
    line = item.get("line")
    # bool является подклассом int, поэтому True отсекаем отдельно
    if not isinstance(line, int) or isinstance(line, bool) or line < 1:
        return False
    if item.get("type") not in TYPES:
        return False
    if item.get("severity") not in SEVERITIES:
        return False
    description = item.get("description")
    if not isinstance(description, str) or not description.strip():
        return False
    return True


def clean_findings(items) -> tuple[list[dict], int]:
    """Возвращает (копии валидных замечаний, число отброшенных).

    Если items не список, возвращает ([], 1). Исходные объекты не меняются.
    """
    if not isinstance(items, list):
        return [], 1
    valid = [dict(item) for item in items if is_valid_finding(item)]
    return valid, len(items) - len(valid)


def parse_findings(text) -> list:
    """Достаёт JSON-список из ответа модели.

    Терпит ограды ```json и текст вокруг: берёт всё от первой "[" до последней "]".
    Если списка нет или JSON битый, бросает исключение (пайплайн запишет его в errors).
    """
    if not isinstance(text, str):
        raise ValueError("ответ модели не является строкой")
    start, end = text.find("["), text.rfind("]")
    if start == -1 or end <= start:
        raise ValueError("в ответе модели нет JSON-списка")
    data = json.loads(text[start:end + 1])
    if not isinstance(data, list):
        raise ValueError("ответ модели не является списком")
    return data
