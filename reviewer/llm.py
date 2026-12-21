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


# ===== веб интерфейс =====
# запускать так: streamlit run llm.py
# я долго думал как сделать без app.py, в итоге сделал прямо тут

def _run_streamlit_app():
    import streamlit as st
    # импорт внутри функции потому что если сверху то пайплайн ломается
    # (проверял, ругается)

    st.set_page_config(page_title="LLM Code Reviewer", layout="wide")
    st.title("LLM Code Reviewer")

    # сайдбар со статой
    with st.sidebar:
        st.header("Статистика")
        if st.button("Сбросить"):
            reset_stats()
            st.rerun()
        s = get_stats()
        st.write("Вызовов:", s["calls"])
        st.write("Токенов:", s["tokens"])
        st.write("Стоимость:", round(s["cost_usd"], 6))

    # два столбца
    c1, c2 = st.columns(2)

    with c1:
        sys_p = st.text_area(
            "System prompt",
            "Ты ревьюер кода. Верни JSON массив findings.",
            height=120
        )
        ag = st.selectbox("Agent", ["reviewer", "security-reviewer", "verifier"])

    with c2:
        code = st.text_area(
            "Код",
            "def foo(x):\n    return x / 0",
            height=120
        )

    if st.button("Проверить"):
        if code.strip() == "":
            st.warning("код пустой")
        else:
            with st.spinner("думаем..."):
                try:
                    res = call_llm(sys_p, code, agent=ag)
                    st.subheader("Что вернула LLM")
                    st.code(res, language="json")

                    # пробуем распарсить, вдруг не json
                    try:
                        data = json.loads(res)
                        st.subheader("Findings")
                        if len(data) > 0:
                            st.dataframe(data)
                        else:
                            st.info("пусто, значит норм")
                    except:
                        # except без типа потому что мне лень было ловить конкретное
                        st.warning("не json, ну и ладно")

                except RuntimeError as e:
                    st.error("ошибка: " + str(e))
                    st.write("наверно ключ не тот или интернет отвалился")

    # статистика внизу
    s2 = get_stats()
    if s2["calls"] > 0:
        st.write("последний вызов, токенов:", s2["tokens"], "цена:", round(s2["cost_usd"], 6))


if __name__ == "__main__":
    _run_streamlit_app()