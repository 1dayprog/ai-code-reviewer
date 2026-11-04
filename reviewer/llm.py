"""Заглушка обёртки над LLM.

Владелец: Backend-разработчик. Замените тела функций, имена и сигнатуры
не меняйте: на них опирается pipeline.py.
"""


def reset_stats() -> None:
    """Обнуляет счётчики вызовов, токенов и стоимости. В заглушке ничего не делает."""


def get_stats() -> dict:
    """Возвращает статистику с ключами calls, tokens, cost_usd."""
    return {"calls": 0, "tokens": 0, "cost_usd": 0.0}


def call_llm(system: str, user: str, agent: str = ""):
    """Отправляет запрос в LLM. В заглушке не реализовано."""
    raise NotImplementedError("Заглушка: реальную обёртку над LLM пишет Backend-разработчик")
