import argparse
import json
import sys

from examples.samples import SAMPLES
from reviewer.pipeline import review


def _key(finding: dict) -> tuple[int, str]:
    return (finding["line"], finding["type"])


def match_findings(predicted: list[dict], expected: list[dict]) -> dict:
    pred_keys = {_key(f) for f in predicted}
    exp_keys = {_key(f) for f in expected}
    tp = pred_keys & exp_keys
    fp = pred_keys - exp_keys
    fn = exp_keys - pred_keys
    return {"tp": len(tp), "fp": len(fp), "fn": len(fn)}


def precision_recall(tp: int, fp: int, fn: int) -> tuple[float, float]:
    precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    return precision, recall


def evaluate(samples: list[dict] | None = None, mode: str = "full") -> dict:
    samples = samples if samples is not None else SAMPLES
    tp = fp = fn = 0
    verdict_ok = 0
    total_seconds = 0.0
    total_tokens = 0
    per_sample = []

    for sample in samples:
        report = review(sample["code"], mode)
        m = match_findings(report["findings"], sample["expected_findings"])
        tp += m["tp"]
        fp += m["fp"]
        fn += m["fn"]

        is_ok = report["verdict"] == sample["expected_verdict"]
        verdict_ok += int(is_ok)

        seconds = report["stats"].get("seconds", 0.0)
        tokens = report["stats"].get("tokens", 0)
        total_seconds += seconds
        total_tokens += tokens

        per_sample.append({
            "id": sample["id"],
            "verdict_pred": report["verdict"],
            "verdict_expected": sample["expected_verdict"],
            "verdict_ok": is_ok,
            "tp": m["tp"],
            "fp": m["fp"],
            "fn": m["fn"],
            "seconds": seconds,
            "tokens": tokens,
            "errors": report["errors"],
        })

    precision, recall = precision_recall(tp, fp, fn)
    n = len(samples) or 1
    return {
        "mode": mode,
        "samples": len(samples),
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "verdict_accuracy": round(verdict_ok / n, 4),
        "avg_seconds": round(total_seconds / n, 3),
        "total_seconds": round(total_seconds, 3),
        "avg_tokens": round(total_tokens / n, 1),
        "total_tokens": total_tokens,
        "per_sample": per_sample,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Оценка AI Code Reviewer")
    parser.add_argument("--mode", default="full", help="single | multi | full")
    parser.add_argument("--json", action="store_true", help="печатать только JSON")
    args = parser.parse_args(argv)

    result = evaluate(mode=args.mode)
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"\n=== Оценка ({result['mode']}) ===")
        print(f"Примеров: {result['samples']}")
        print(f"TP={result['tp']}  FP={result['fp']}  FN={result['fn']}")
        print(f"Precision: {result['precision']}")
        print(f"Recall:    {result['recall']}")
        print(f"Verdict accuracy: {result['verdict_accuracy']}")
        print(f"Среднее время: {result['avg_seconds']} с (всего {result['total_seconds']} с)")
        print(f"Средние токены: {result['avg_tokens']} (всего {result['total_tokens']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
