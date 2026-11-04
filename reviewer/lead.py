"""Lead Reviewer: склейка замечаний всех агентов в один отчёт (без LLM)."""

from reviewer.schema import (
    SEVERITY_ORDER,
    VERDICT_FIX,
    VERDICT_OK,
    clean_findings,
)


def _merge_group(group: list[dict]) -> dict:
    """Из группы дублей оставляет одно замечание с наивысшей серьёзностью."""
    # min() при равенстве возвращает первый встреченный элемент
    best = dict(min(group, key=lambda f: SEVERITY_ORDER[f["severity"]]))

    names = []
    for finding in group:
        name = finding.get("agent")
        if name and name not in names:
            names.append(name)
    if names:
        best["agent"] = "+".join(names)

    if any("verified" in finding for finding in group):
        best["verified"] = all(finding.get("verified") is True for finding in group)
    return best


def lead_reviewer(findings: list[dict]) -> dict:
    """Убирает дубли по (line, type), сортирует и выносит вердикт.

    Возвращает {"verdict": "LGTM" | "Changes Requested", "findings": [...]}.
    """
    clean, _ = clean_findings(findings)

    # Группируем по ключу (line, type); dict сохраняет порядок появления
    groups: dict[tuple, list[dict]] = {}
    for finding in clean:
        key = (finding["line"], finding["type"])
        groups.setdefault(key, []).append(finding)

    merged = [_merge_group(group) for group in groups.values()]
    merged.sort(key=lambda f: (SEVERITY_ORDER[f["severity"]], f["line"], f["type"]))

    has_serious = any(f["severity"] in ("high", "medium") for f in merged)
    verdict = VERDICT_FIX if has_serious else VERDICT_OK
    return {"verdict": verdict, "findings": merged}
