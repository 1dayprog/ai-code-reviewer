"""Реэкспорт агентов.

pipeline.py вызывает их как agents.security_agent(...), чтобы тесты
и коллеги могли подменять функции через monkeypatch.
"""

from reviewer.agents.logic import logic_agent
from reviewer.agents.security import security_agent
from reviewer.agents.universal import universal_agent
from reviewer.agents.verifier import verifier_agent

__all__ = ["security_agent", "logic_agent", "universal_agent", "verifier_agent"]
