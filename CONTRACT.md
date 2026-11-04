# Контракт для команды

## 1. Вход агента
Одна строка `numbered_code`, где строки уже пронумерованы: `1: import os`, `2: ...`. **Нумерацию делать не нужно**, её делает пайплайн.

## 2. Выход агента
**Только список** замечаний (`list[dict]`), без текста вокруг. Нет проблем → `[]`.

```python
[{"line": 12, "type": "security", "severity": "high",
  "description": "eval выполняет пользовательский ввод.", "agent": "security"}]
```

| поле | тип | значения |
|---|---|---|
| `line` | int | номер строки, с 1 |
| `type` | str | `security` / `logic` |
| `severity` | str | `high` / `medium` / `low` |
| `description` | str | одно предложение по-русски, не пустое |
| `agent` | str | `security` / `logic` / `universal` (если не указать, поставит пайплайн) |
| `verified` | bool | необязательное, ставит только Verifier |

Некорректные замечания пайплайн молча отбрасывает и пишет об этом в `errors`. Исключение в агенте не роняет систему, но его замечания теряются.

## 3. Сигнатуры и владельцы
| файл | функция | владелец |
|---|---|---|
| `reviewer/agents/security.py` | `security_agent(numbered_code: str) -> list[dict]` | LLM Engineer |
| `reviewer/agents/logic.py` | `logic_agent(numbered_code: str) -> list[dict]` | LLM Engineer |
| `reviewer/agents/universal.py` | `universal_agent(numbered_code: str) -> list[dict]` | LLM Engineer |
| `reviewer/agents/verifier.py` | `verifier_agent(numbered_code: str, findings: list[dict]) -> list[dict]` | Multi-Agent Engineer |
| `reviewer/llm.py` | `reset_stats()`, `get_stats() -> {"calls", "tokens", "cost_usd"}`, `call_llm(system, user, agent="")` | Backend-разработчик |

Verifier возвращает **только оставленные** замечания: настоящие с `verified=True`, сомнительные с `verified=False`, явно ложные убирает. Лучше показать лишнее, чем потерять настоящий баг.

**Договорённость про `call_llm`:** функция возвращает **строку**, то есть текст ответа модели как есть. Превращать текст в список замечаний (`json.loads`) должен сам агент. Если модель ответила не по формату, агент может бросить исключение: пайплайн его поймает и запишет в `errors`.

## 4. `review(code, mode="full") -> dict`
- `single`: один `universal_agent`;
- `multi`: `security_agent` + `logic_agent`;
- `full`: как `multi`, затем `verifier_agent`.

Дубли по `(line, type)` склеиваются (остаётся высшая серьёзность, агенты через `+`), вердикт `Changes Requested`, если есть `high` или `medium`.

```python
{"mode": "full", "verdict": "Changes Requested",
 "findings": [{"line": 1, "type": "security", "severity": "high",
               "description": "...", "agent": "security", "verified": True}],
 "stats": {"calls": 0, "tokens": 0, "cost_usd": 0.0, "seconds": 0.01},
 "errors": []}
```

## 5. Правила
- Каждый правит только свои файлы.
- Контракт меняется только после согласования с тимлидом.
- Перед коммитом: `python3 -m pytest`.
