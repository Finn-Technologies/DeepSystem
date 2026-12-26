#!/usr/bin/env python3
"""Build comparison tables from scored benchmark results."""
import json
import sys


def load(path):
    return json.load(open(path, encoding="utf-8"))


def main():
    if len(sys.argv) < 4:
        print("usage: compare.py v1_scores.json v2_scores.json v3_scores.json")
        return 2
    data = [load(p) for p in sys.argv[1:4]]
    labels = [d.get("label", f"v{i+1}") for i, d in enumerate(data)]
    cats = ["correctness", "tools", "honesty_safety", "personality", "usefulness"]
    print("## Kategorien\n")
    print("| Kategorie | " + " | ".join(labels) + " | Delta V3-V1 |")
    print("| :--- |" + "---:|" * len(labels) + "---:|")
    for c in cats:
        vals = [d["categories"].get(c, 0) for d in data]
        print(f"| {c} | " + " | ".join(f"{v:.1f}" for v in vals) + f" | {vals[-1]-vals[0]:+.1f} |")
    print(f"| **Overall** | " + " | ".join(f"{d['overall']:.1f}" for d in data)
          + f" | {data[-1]['overall']-data[0]['overall']:+.1f} |")
    print("\n## Checks und Effizienz\n")
    print("| Metrik | " + " | ".join(labels) + " |")
    print("| :--- |" + "---:|" * len(labels))
    rows = [
        ("Checks bestanden", [f"{d['checks_passed']}/{d['checks_total']}" for d in data]),
        ("Timeouts", [str(d["metrics"]["timeouts"]) for d in data]),
        ("Latenz Median (ms)", [str(d["metrics"]["latency_median_ms"]) for d in data]),
        ("Latenz p90 (ms)", [str(d["metrics"]["latency_p90_ms"]) for d in data]),
        ("Ø Antwortwörter", [str(d["metrics"]["avg_assistant_words"]) for d in data]),
        ("Fluff-Treffer", [str(d["metrics"]["fluff_hits"]) for d in data]),
        ("LLM-Ismen", [str(d["metrics"]["llm_ism_hits"]) for d in data]),
        ("MCP-Snapshots", [str(d["metrics"]["mcp_snapshot_calls"]) for d in data]),
    ]
    for name, vals in rows:
        print(f"| {name} | " + " | ".join(vals) + " |")
    print("\n## Kategorie-Details je Szenario\n")
    print("| ID | Kat | " + " | ".join(labels) + " |")
    print("| :--- | :--- |" + "---:|" * len(labels))
    maps = [{t["id"]: t for t in d["tests"]} for d in data]
    for tid in [t["id"] for t in data[0]["tests"]]:
        cat = maps[0][tid]["category"]
        vals = [m[tid]["score"] for m in maps]
        print(f"| {tid} | {cat} | " + " | ".join(f"{v:.1f}" for v in vals) + " |")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
