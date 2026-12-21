"""Веб-интерфейс для демонстрации (Streamlit).

Запуск: streamlit run app.py
Логика и обёртка LLM лежат в reviewer/llm.py — здесь только точка входа.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from reviewer.llm import _run_streamlit_app

if __name__ == "__main__":
    _run_streamlit_app()