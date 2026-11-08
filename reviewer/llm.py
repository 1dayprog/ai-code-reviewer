"""Обёртка над LLM (GigaChat).

Владелец: Backend-разработчик. Имена и сигнатуры функций не меняйте:
на них опирается pipeline.py. Без GIGACHAT_CREDENTIALS работает оффлайн-заглушка.
"""
import os
import json
import time
import logging
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger(__name__)

_stats = {"calls": 0, "tokens": 0, "cost_usd": 0.0}
_log: list[dict] = []
PRICE_INPUT_PER_1K = 0.0005
PRICE_OUTPUT_PER_1K = 0.001

def reset_stats() -> None:
    """Обнуляет счётчики вызовов, токенов и стоимости."""
    _stats["calls"] = 0
    _stats["tokens"] = 0
    _stats["cost_usd"] = 0.0
    _log.clear()


def get_stats() -> dict:
    """Возвращает статистику с ключами calls, tokens, cost_usd."""
    return dict(_stats)

def call_llm(system: str, user: str, agent: str = ""):
    """Отправляет запрос в LLM и возвращает текст ответа.

    Без ключа возвращает оффлайн-заглушку. При сбое LLM бросает RuntimeError,
    pipeline.py запишет его в errors (а не выдаст ложный LGTM).
    """
    started = time.perf_counter()

    creds = os.getenv("GIGACHAT_CREDENTIALS")

    # Инициализируем заранее, чтобы переменные существовали при любом сценарии.
    tokens_in = 0
    tokens_out = 0
    model = os.getenv("LLM_MODEL", "GigaChat-2")

    if not creds:
        # Оффлайн-заглушка: без ключа не ходим в сеть, возвращаем валидный JSON
        # под контракт reviewer/schema.py.
        label = agent or "default"
        if "verifier" in label:
            text = "[]"
        else:
            if "security" in label:
                finding_type = "security"
                severity = "high"
            else:
                finding_type = "logic"
                severity = "medium"
            payload = [{
                "type": finding_type,
                "line": 1,
                "severity": severity,
                "description": f"stub from {label}",
                "message": f"stub from {label}",  # оставлено для совместимости
                "agent": label,
            }]
            text = json.dumps(payload, ensure_ascii=False)
        tokens_in = max(1, (len(system) + len(user)) // 4)
        tokens_out = max(1, len(text) // 4)
    else:
        try:
            from gigachat import GigaChat
            from gigachat.models import Chat, Messages, MessagesRole

            with GigaChat(
                credentials=creds,
                scope=os.getenv("GIGACHAT_SCOPE", "GIGACHAT_API_PERS"),
                verify_ssl_certs=False,
                model=model,
                timeout=30.0,
            ) as giga:
                chat = Chat(messages=[
                    Messages(role=MessagesRole.SYSTEM, content=system),
                    Messages(role=MessagesRole.USER, content=user),
                ])
                resp = giga.chat(chat)
                text = (resp.choices[0].message.content or "") if resp.choices else ""
                usage = resp.usage
                tokens_in = usage.prompt_tokens if usage else 0
                tokens_out = usage.completion_tokens if usage else 0
        except Exception as exc:
            # Сеть/авторизация: не прячем сбой под видом пустого ответа,
            # иначе система выдаст ложный LGTM. pipeline.py поймает исключение.
            logger.warning("LLM call failed agent=%s: %s", agent, exc)
            _stats["calls"] += 1
            raise RuntimeError(f"LLM недоступна: {exc}") from exc

    cost = (tokens_in / 1000) * PRICE_INPUT_PER_1K + (tokens_out / 1000) * PRICE_OUTPUT_PER_1K
    elapsed = time.perf_counter() - started

    _stats["calls"] += 1
    _stats["tokens"] += tokens_in + tokens_out
    _stats["cost_usd"] += cost
    _log.append({
        "agent": agent or "default",
        "model": model,
        "tokens_in": tokens_in,
        "tokens_out": tokens_out,
        "cost_usd": round(cost, 6),
        "elapsed_sec": round(elapsed, 3),
    })
    logger.info("LLM call agent=%s tokens=%s cost=%.6f", agent, tokens_in + tokens_out, cost)
    return text
