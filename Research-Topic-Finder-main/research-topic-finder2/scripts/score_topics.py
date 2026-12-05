#!/usr/bin/env python3
"""Rank candidate research topics from strongest to weakest.

Input JSON (list):
[
  {"id": "T1", "title": "...",
   "gap_novelty": {"score": 4, "why": "..."},
   "data": {"score": 5, "why": "..."},
   "impact": {"score": 3, "why": "..."}}
]
Scores are 1-5. Default weights: gap_novelty 0.4, data 0.35, impact 0.25.
A topic whose data score is 1 or 2 is capped: data is a hard feasibility requirement.

Usage: python score_topics.py scores.json [--md ranking.md] [--weights 0.4 0.35 0.25]
"""
import argparse
import json

CRITERIA = [("gap_novelty", "Gap size and novelty"), ("data", "Data availability and quality"),
            ("impact", "Publication and impact chance")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("scores")
    ap.add_argument("--md")
    ap.add_argument("--weights", nargs=3, type=float, default=[0.4, 0.35, 0.25])
    a = ap.parse_args()
    if abs(sum(a.weights) - 1) > 1e-6:
        raise SystemExit("weights must sum to 1")
    with open(a.scores, encoding="utf-8") as f:
        topics = json.load(f)
    rows = []
    for t in topics:
        vals = []
        for key, _ in CRITERIA:
            s = t[key]["score"]
            if not 1 <= s <= 5:
                raise SystemExit(f"{t['id']}: {key} score {s} outside 1-5")
            vals.append(s)
        total = sum(w * v for w, v in zip(a.weights, vals))
        capped = vals[1] <= 2
        if capped:
            total = min(total, 3.0)
        rows.append((total, capped, t, vals))
    rows.sort(key=lambda r: r[0], reverse=True)

    lines = ["| Rank | Topic | " + " | ".join(n for _, n in CRITERIA) + " | Total |", "|---|---|---|---|---|---|"]
    for i, (total, capped, t, vals) in enumerate(rows, 1):
        flag = " (capped: weak data)" if capped else ""
        lines.append(f"| {i} | {t['id']} {t['title']} | " + " | ".join(str(v) for v in vals) + f" | {total:.2f}{flag} |")
    lines.append("")
    for i, (total, capped, t, vals) in enumerate(rows, 1):
        lines.append(f"**{i}. {t['id']} {t['title']}**")
        for (key, name), v in zip(CRITERIA, vals):
            lines.append(f"- {name} ({v}/5): {t[key].get('why', '')}")
        lines.append("")
    text = "\n".join(lines)
    print(text)
    if a.md:
        with open(a.md, "w", encoding="utf-8") as f:
            f.write(text)


if __name__ == "__main__":
    main()
