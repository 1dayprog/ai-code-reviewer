"""
Сравнение режимов single / multi / full на размеченном примере.

Запуск из корня проекта:
    python -m scripts.compare_modes
"""

import json
import statistics
import time
from pathlib import Path

from reviewer.pipeline import review


# Разметка examples/demo.py: три заложенные ошибки
GROUND_TRUTH = [
    {"line": 6,  "type": "logic",    "desc": "деление на ноль при пустом списке"},
    {"line": 12, "type": "security", "desc": "eval пользовательского ввода"},
    {"line": 17, "type": "logic",    "desc": "выход за границу списка"},
]

LINE_TOL = 1  # известный сдвиг номера строки на ±1


def match(finding, truth) -> bool:
    try:
        return abs(int(finding.get("line", -999)) - truth["line"]) <= LINE_TOL
    except (TypeError, ValueError):
        return False


def score(findings, truths):
    matched_truths = set()
    tp_findings = 0
    for f in findings:
        hit = None
        for ti, t in enumerate(truths):
            if ti not in matched_truths and match(f, t):
                hit = ti
                break
        if hit is not None:
            matched_truths.add(hit)
            tp_findings += 1
    total = len(findings)
    precision = tp_findings / total if total else 0.0
    recall = len(matched_truths) / len(truths) if truths else 0.0
    return {
        "total_findings": total,
        "tp_findings": tp_findings,
        "fp_or_dup": total - tp_findings,
        "precision": precision,
        "recall": recall,
        "missed_truths": [i for i in range(len(truths)) if i not in matched_truths],
    }


def _extract_findings(res):
    if isinstance(res, list):
        return res
    if isinstance(res, dict):
        for key in ("findings", "final_findings", "issues", "results"):
            val = res.get(key)
            if isinstance(val, list):
                return val
        report = res.get("report")
        if isinstance(report, dict):
            for key in ("findings", "issues", "results"):
                val = report.get(key)
                if isinstance(val, list):
                    return val
    return []


def _extract_tokens(res):
    if isinstance(res, dict):
        for key in ("tokens", "total_tokens", "token_usage"):
            val = res.get(key)
            if isinstance(val, (int, float)):
                return int(val)
    return 0


def run_mode(mode, code, runs=1):
    times, tokens, findings_list, errors = [], [], [], []
    for _ in range(runs):
        t0 = time.perf_counter()
        try:
            res = review(code, mode=mode)
        except Exception as e:
            errors.append(str(e))
            continue
        times.append(time.perf_counter() - t0)
        findings_list.append(_extract_findings(res))
        tokens.append(_extract_tokens(res))

    if not findings_list:
        return {"mode": mode, "error": errors[:1] or ["no runs"]}

    findings = findings_list[-1]
    s = score(findings, GROUND_TRUTH)
    return {
        "mode": mode,
        "avg_time_s": round(statistics.mean(times), 2),
        "avg_tokens": int(statistics.mean(tokens)) if tokens else 0,
        "findings": findings,
        **s,
    }


def main():
    code_path = Path("examples/demo.py")
    code = code_path.read_text(encoding="utf-8")

    modes = ["single", "multi", "full"]
    rows = []
    for m in modes:
        print(f"Запуск режима {m}...")
        rows.append(run_mode(m, code))

    print("\n=== СРАВНЕНИЕ РЕЖИМОВ (examples/demo.py) ===")
    header = (
        f"{'режим':<8}{'найдено':<10}{'TP':<5}{'FP/дуб':<8}"
        f"{'precision':<11}{'recall':<9}{'время,с':<9}{'токены':<8}"
    )
    print(header)
    print("-" * len(header))
    for r in rows:
        if "error" in r:
            print(f"{r['mode']:<8} ОШИБКА: {r['error']}")
            continue
        print(
            f"{r['mode']:<8}{r['total_findings']:<10}{r['tp_findings']:<5}"
            f"{r['fp_or_dup']:<8}{r['precision']:<11.2f}{r['recall']:<9.2f}"
            f"{r['avg_time_s']:<9}{r['avg_tokens']:<8}"
        )

    print("\nДетали по замечаниям:")
    for r in rows:
        if "error" in r:
            continue
        print(f"\n[{r['mode']}]")
        for f in r["findings"]:
            print(
                f"  строка {f.get('line')}: {f.get('type')} — {f.get('description')} "
                f"(verified={f.get('verified')})"
            )

    Path("reports").mkdir(exist_ok=True)
    out = Path("reports/compare_modes.json")
    out.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nПолные результаты: {out}")


if __name__ == "__main__":
    main()