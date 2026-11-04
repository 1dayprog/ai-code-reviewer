# AI Code Reviewer

Мультиагентная система, которая проверяет Python-код на уязвимости и ошибки логики и выдаёт вердикт `LGTM` или `Changes Requested`. Сейчас вместо настоящих агентов стоят заглушки.

**Запуск:** `python3 -m reviewer.pipeline examples/demo.py --mode full` (режимы `single`, `multi`, `full`; `--json` для JSON; `-` вместо пути читает код из stdin).
**Тесты:** `pip install -r requirements.txt`, затем `python3 -m pytest`.

```
reviewer/schema.py      контракт данных      reviewer/agents/security.py   Security Agent
reviewer/lead.py        склейка и вердикт    reviewer/agents/logic.py      Logic Agent
reviewer/pipeline.py    конвейер и CLI       reviewer/agents/universal.py  Universal Agent
reviewer/llm.py         обёртка над LLM      reviewer/agents/verifier.py   Verifier Agent
examples/demo.py        код с багами         tests/                        pytest
```

**Как заменить заглушку:** откройте свой файл в `reviewer/agents/`, замените тело функции, сигнатуру не меняйте. Формат ответа описан в [CONTRACT.md](CONTRACT.md). Перед коммитом запустите `python3 -m pytest`.
