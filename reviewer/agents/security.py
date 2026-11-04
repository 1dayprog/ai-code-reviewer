"""Security Agent: ищет уязвимости в коде.

Принимает: numbered_code, строку кода с нумерацией вида "1: ...".
Настоящая версия должна вернуть список замечаний type="security"
в формате CONTRACT.md (пустой список, если проблем нет).
Владелец: LLM Engineer.
Замените тело функции, сигнатуру не меняйте.
"""


def security_agent(numbered_code: str) -> list[dict]:
    """Заглушка: одно фиксированное замечание на строке 1."""
    return [
        {
            "line": 1,
            "type": "security",
            "severity": "high",
            "description": "Заглушка Security Agent: тестовое замечание.",
            "agent": "security",
        }
    ]
