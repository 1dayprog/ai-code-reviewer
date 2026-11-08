"""
  Verifier Agent: перепроверяет замечания других агентов (режим full).

  Принимает:
       numbered_code (код с нумерацией "1: ...") и findings (список замечаний в формате CONTRACT.md).
  Возвращает:
  - настоящие проблемы с verified=True;
  - сомнительные (нет вердикта от модели) с verified=False;
  - явно ложные убирает из списка.
"""

from reviewer.llm import call_llm
from reviewer.schema import parse_findings

SYSTEM = """
Ты - Verifier Agent системы AI Code Reviewer. Тебе дают Python-код с номерами строк
и пронумерованный список замечаний, найденных другими проверяющими.

Для КАЖДОГО замечания самостоятельно реши, является ли оно настоящей проблемой
именно в этом коде. Будь скептичен: отклоняй замечания, которые неверны,
надуманы, преувеличены или относятся к коду, которого здесь нет.

ФОРМАТ ОТВЕТА:
    Верни строго JSON-массив без Markdown и пояснений вне JSON.
    Один элемент на каждое замечание:
    [{"id": <номер замечания>, "valid": true или false, "reason": "<коротко по-русски>"}]
"""


def verifier_agent(numbered_code: str, findings: list[dict]) -> list[dict]:
    if not findings:
        return []

    items = [
        f"{i}: строка {f['line']}, тип {f['type']}, {f['description']}"
        for i, f in enumerate(findings, start=1)
    ]
    user = f"Код:\n{numbered_code}\n\nЗамечания:\n" + "\n".join(items)

    verdicts = parse_findings(call_llm(SYSTEM, user, "verifier"))
    by_id = {v.get("id"): v for v in verdicts if isinstance(v, dict)}

    result = []
    for i, finding in enumerate(findings, start=1):
        verdict = by_id.get(i)
        new_finding = dict(finding)
        if verdict is None:
            new_finding["verified"] = False       # вердикта нет: оставляем как сомнительное
        elif verdict.get("valid") is True:
            new_finding["verified"] = True
        else:
            continue                              # явно ложное: убираем
        if verdict and verdict.get("reason"):
            new_finding["verifier_comment"] = str(verdict["reason"])
        result.append(new_finding)
    return result
