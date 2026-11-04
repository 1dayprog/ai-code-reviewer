"""Universal Agent: один агент ищет и уязвимости, и ошибки логики (режим single).

Принимает: numbered_code, строку кода с нумерацией вида "1: ...".
Настоящая версия должна вернуть список замечаний обоих типов
в формате CONTRACT.md (пустой список, если проблем нет).
Владелец: LLM Engineer.
Замените тело функции, сигнатуру не меняйте.
"""


def universal_agent(numbered_code: str) -> list[dict]:
    """Заглушка: по одному замечанию каждого типа на строке 1."""
    return [
        {
            "line": 1,
            "type": "security",
            "severity": "high",
            "description": "Заглушка Universal Agent: тестовое замечание по безопасности.",
            "agent": "universal",
        },
        {
            "line": 1,
            "type": "logic",
            "severity": "medium",
            "description": "Заглушка Universal Agent: тестовое замечание по логике.",
            "agent": "universal",
        },
    ]
