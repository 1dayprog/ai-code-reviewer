"""Logic Agent: ищет ошибки логики в коде.

Принимает: numbered_code, строку кода с нумерацией вида "1: ...".
Настоящая версия должна вернуть список замечаний type="logic"
в формате CONTRACT.md (пустой список, если проблем нет).
Владелец: LLM Engineer.
Замените тело функции, сигнатуру не меняйте.
"""


def logic_agent(numbered_code: str) -> list[dict]:
    """Заглушка: два замечания на одной строке, чтобы проверить склейку дублей."""
    return [
        {
            "line": 1,
            "type": "logic",
            "severity": "medium",
            "description": "Заглушка Logic Agent: тестовое замечание средней серьёзности.",
            "agent": "logic",
        },
        {
            "line": 1,
            "type": "logic",
            "severity": "low",
            "description": "Заглушка Logic Agent: тестовый дубль низкой серьёзности.",
            "agent": "logic",
        },
    ]
