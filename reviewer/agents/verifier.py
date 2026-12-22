"""
Verifier Agent: перепроверяет замечания других агентов (режим full).

Принимает:
    numbered_code (код с нумерацией "1: ...") и findings (список замечаний в формате CONTRACT.md).
Возвращает:
    - настоящие проблемы с verified=True;
    - сомнительные (нет вердикта от модели) с verified=False;
    - явно ложные убирает из списка.
"""

import json
import re

from reviewer.llm import call_llm

SYSTEM = """
Ты - Verifier Agent системы AI Code Reviewer. Тебе дают Python-код с номерами строк
и пронумерованный список замечаний, найденных другими проверяющими.

Для КАЖДОГО замечания самостоятельно реши, является ли оно настоящей проблемой
именно в этом коде. Будь скептичен: отклоняй замечания, которые неверны,
надуманы, преувеличены или относятся к коду, которого здесь нет.
Также проверяй, что номер строки действительно указывает на описанный код.

ФОРМАТ ОТВЕТА:
    Верни строго JSON-массив без Markdown и пояснений вне JSON.
    Один элемент на каждое замечание, id — целое число от 1 до N (как в списке):
    [{"id": <номер>, "valid": true или false, "reason": "<коротко по-русски>"}]
"""


def _as_int_id(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _as_bool(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    if isinstance(value, str):
        s = value.strip().lower()
        if s in ("true", "да", "yes", "1"):
            return True
        if s in ("false", "нет", "no", "0"):
            return False
    return None


def _parse_verdicts(raw) -> list[dict]:
    if isinstance(raw, list):
        return [v for v in raw if isinstance(v, dict)]
    if isinstance(raw, dict):
        for key in ("verdicts", "items", "results"):
            if isinstance(raw.get(key), list):
                return [v for v in raw[key] if isinstance(v, dict)]
        if "id" in raw and "valid" in raw:
            return [raw]
        return []
    if not isinstance(raw, str):
        return []

    text = raw.strip()
    m = re.search(r"\[.*\]", text, re.DOTALL)
    if m:
        text = m.group(0)
    try:
        data = json.loads(text)
    except Exception:
        return []
    if isinstance(data, list):
        return [v for v in data if isinstance(v, dict)]
    if isinstance(data, dict) and "id" in data:
        return [data]
    return []


def _max_line_number(numbered_code: str) -> int:
    nums = [int(m) for m in re.findall(r"^\s*(\d+):", numbered_code, re.MULTILINE)]
    return max(nums) if nums else 0


def _line_in_bounds(line, numbered_code: str) -> bool:
    try:
        n = int(line)
    except (TypeError, ValueError):
        return False
    return 1 <= n <= max(_max_line_number(numbered_code), 1)


def verifier_agent(numbered_code: str, findings: list[dict]) -> list[dict]:
    if not findings:
        return []

    items = [
        f"{i}: строка {f.get('line')}, тип {f.get('type')}, {f.get('description')}"
        for i, f in enumerate(findings, start=1)
    ]
    user = f"Код:\n{numbered_code}\n\nЗамечания:\n" + "\n".join(items)

    try:
        raw = call_llm(SYSTEM, user, "verifier")
    except Exception as e:
        # отказоустойчивость: не роняем конвейер
        return [
            {**f, "verified": False, "verifier_comment": f"verifier unavailable: {e}"}
            for f in findings
        ]

    verdicts = _parse_verdicts(raw)
    by_id: dict[int, dict] = {}
    for v in verdicts:
        vid = _as_int_id(v.get("id"))
        if vid is not None and vid not in by_id:
            by_id[vid] = v

    result = []
    for i, finding in enumerate(findings, start=1):
        verdict = by_id.get(i)
        new_finding = dict(finding)

        if verdict is None:
            new_finding["verified"] = False
            if not _line_in_bounds(finding.get("line"), numbered_code):
                new_finding["verifier_comment"] = "line out of bounds; no verdict"
            else:
                new_finding["verifier_comment"] = "no verdict from model"
            result.append(new_finding)
            continue

        valid = _as_bool(verdict.get("valid"))
        if valid is None:
            new_finding["verified"] = False
            new_finding["verifier_comment"] = "unparseable verdict"
            result.append(new_finding)
            continue

        if not valid:
            continue  

        new_finding["verified"] = True
        if verdict.get("reason"):
            new_finding["verifier_comment"] = str(verdict["reason"])
        result.append(new_finding)

    return result