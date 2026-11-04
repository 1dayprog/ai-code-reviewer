"""Конвейер: нумерация строк, вызов агентов, склейка, запуск из терминала."""

import argparse
import json
import sys
import time

from reviewer import agents, llm
from reviewer.lead import lead_reviewer
from reviewer.schema import MODES, VERDICT_OK, clean_findings


def add_line_numbers(code: str) -> str:
    """Нумерует строки кода с 1 в формате "N: текст"."""
    lines = code.splitlines()
    return "\n".join(f"{i}: {line}" for i, line in enumerate(lines, start=1))


def _run_agent(name: str, func, args: tuple, errors: list) -> list[dict] | None:
    """Вызывает агента и чистит ответ. При сбое или не-списке возвращает None."""
    try:
        result = func(*args)
    except Exception as exc:
        errors.append(f"{name}: {type(exc).__name__}: {exc}")
        return None
    if not isinstance(result, list):
        errors.append(f"{name}: вернул {type(result).__name__} вместо списка")
        return None
    findings, dropped = clean_findings(result)
    if dropped > 0:
        errors.append(f"{name}: отброшено {dropped} некорректных замечаний")
    return findings


def _call_finder(name: str, func, numbered: str, errors: list) -> list[dict]:
    """Вызывает агента-искателя и подписывает замечания его именем."""
    findings = _run_agent(f"{name}_agent", func, (numbered,), errors) or []
    for finding in findings:
        finding.setdefault("agent", name)
    return findings


def review(code: str, mode: str = "full") -> dict:
    """Проверяет код и возвращает отчёт: mode, verdict, findings, stats, errors."""
    if mode not in MODES:
        raise ValueError(f"Неизвестный режим '{mode}'. Допустимые режимы: {', '.join(MODES)}")
    zero_stats = {"calls": 0, "tokens": 0, "cost_usd": 0.0, "seconds": 0.0}
    if not code.strip():
        return {"mode": mode, "verdict": VERDICT_OK, "findings": [],
                "stats": zero_stats, "errors": []}

    llm.reset_stats()
    start = time.perf_counter()
    numbered = add_line_numbers(code)
    errors: list[str] = []

    if mode == "single":
        findings = _call_finder("universal", agents.universal_agent, numbered, errors)
    else:
        findings = _call_finder("security", agents.security_agent, numbered, errors)
        findings += _call_finder("logic", agents.logic_agent, numbered, errors)

    if mode == "full":
        checked = _run_agent("verifier_agent", agents.verifier_agent, (numbered, findings), errors)
        if checked is None:
            findings = [{**f, "verified": False} for f in findings]
        else:
            findings = checked

    report = lead_reviewer(findings)
    try:
        stats = dict(llm.get_stats())
    except Exception:
        stats = dict(zero_stats)
    stats["seconds"] = round(time.perf_counter() - start, 2)
    return {"mode": mode, "verdict": report["verdict"], "findings": report["findings"],
            "stats": stats, "errors": errors}


def print_report(report: dict) -> None:
    """Печатает отчёт в терминал в читаемом виде."""
    print(f"\n=== {report['verdict']} ===  (режим: {report['mode']})\n")
    if report["findings"]:
        print(f"{'строка':>6}  {'тип':<8}  {'серьёзн.':<8}  {'проверено':<9}  {'кто нашёл':<16}  описание")
        for f in report["findings"]:
            checked = {True: "да", False: "нет"}.get(f.get("verified"), "-")
            print(f"{f['line']:>6}  {f['type']:<8}  {f['severity']:<8}  {checked:<9}  "
                  f"{f.get('agent', '?'):<16}  {f['description']}")
    else:
        print("Замечаний нет.")
    s = report["stats"]
    print(f"\nВызовов LLM: {s['calls']}, токенов: {s['tokens']}, "
          f"стоимость: ${s['cost_usd']}, время: {s['seconds']} с")
    if report["errors"]:
        print("\nОшибки:")
        for error in report["errors"]:
            print(f"  - {error}")


def main(argv: list[str] | None = None) -> int:
    """Точка входа: python3 -m reviewer.pipeline <путь|-> [--mode ...] [--json]."""
    parser = argparse.ArgumentParser(description="AI Code Reviewer")
    parser.add_argument("path", help="путь к файлу с кодом или '-' для stdin")
    parser.add_argument("--mode", default="full", help="single | multi | full")
    parser.add_argument("--json", action="store_true", help="печатать только JSON")
    args = parser.parse_args(argv)

    if args.mode not in MODES:
        print(f"Ошибка: неизвестный режим '{args.mode}'. Допустимые: {', '.join(MODES)}",
              file=sys.stderr)
        return 2
    try:
        if args.path == "-":
            code = sys.stdin.read()
        else:
            with open(args.path, encoding="utf-8") as file:
                code = file.read()
    except FileNotFoundError:
        print(f"Ошибка: файл '{args.path}' не найден", file=sys.stderr)
        return 1
    except (OSError, UnicodeDecodeError):
        print(f"Ошибка: не удалось прочитать файл '{args.path}'", file=sys.stderr)
        return 1

    report = review(code, args.mode)
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print_report(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
