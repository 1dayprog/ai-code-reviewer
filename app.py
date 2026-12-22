"""Веб-интерфейс для демонстрации (Streamlit).

Запуск: streamlit run app.py
Использует тот же конвейер, что и CLI: reviewer.pipeline.review.
"""
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from reviewer.pipeline import review

DEMO_PATH = ROOT / "examples" / "demo.py"
MODE_HELP = {
    "single": "один универсальный агент",
    "multi": "Security + Logic",
    "full": "Security + Logic + Verifier",
}

st.set_page_config(page_title="AI Code Reviewer", layout="wide")
st.title("AI Code Reviewer")

with st.sidebar:
    st.header("Режим")
    mode = st.radio("Режим проверки", list(MODE_HELP), index=2,
                    format_func=lambda m: f"{m}: {MODE_HELP[m]}")
    st.caption("Без GIGACHAT_CREDENTIALS работает оффлайн-заглушка.")

default_code = DEMO_PATH.read_text(encoding="utf-8") if DEMO_PATH.exists() else ""
code = st.text_area("Python-код для проверки", default_code, height=320)

if st.button("Проверить"):
    if not code.strip():
        st.warning("Код пустой")
    else:
        with st.spinner("Агенты проверяют код..."):
            report = review(code, mode)

        verdict = report["verdict"]
        if verdict == "LGTM":
            st.success(f"Вердикт: {verdict}")
        elif verdict == "Changes Requested":
            st.error(f"Вердикт: {verdict}")
        else:
            st.warning(f"Вердикт: {verdict} (часть проверки не удалась, см. ошибки)")

        if report["findings"]:
            rows = [{
                "строка": f["line"],
                "тип": f["type"],
                "серьёзность": f["severity"],
                "проверено": {True: "да", False: "нет"}.get(f.get("verified"), "-"),
                "кто нашёл": f.get("agent", "?"),
                "описание": f["description"],
            } for f in report["findings"]]
            st.dataframe(rows)
        else:
            st.info("Замечаний нет")

        s = report["stats"]
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Вызовов LLM", s["calls"])
        c2.metric("Токенов", s["tokens"])
        c3.metric("Стоимость (оценка), $", s["cost_usd"])
        c4.metric("Время, с", s["seconds"])

        if report["errors"]:
            st.subheader("Ошибки")
            for error in report["errors"]:
                st.write("- " + error)
