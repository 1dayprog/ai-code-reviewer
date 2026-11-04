"""Verifier Agent: перепроверяет замечания других агентов (режим full).

Принимает: numbered_code (код с нумерацией "1: ...") и findings
(список замечаний в формате CONTRACT.md).
Настоящая версия должна вернуть ТОЛЬКО оставленные замечания:
  - настоящие проблемы с verified=True;
  - сомнительные оставить с verified=False;
  - явно ложные убрать из списка.
Лучше показать лишнее, чем потерять настоящий баг.
Пустой список означает «все замечания отклонены».
Владелец: Multi-Agent Engineer.
Замените тело функции, сигнатуру не меняйте.
"""


def verifier_agent(numbered_code: str, findings: list[dict]) -> list[dict]:
    """Заглушка: подтверждает все замечания (копии с verified=True)."""
    return [{**finding, "verified": True} for finding in findings]
