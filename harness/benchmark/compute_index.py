#!/usr/bin/env python3
"""Build the DeepSystem Harness Index from all fixed suites for Legacy V1, Intermediate V2 and New V3."""
import json, os, statistics

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "results")
VERSIONS = ["v1", "v2", "v3"]
LABELS = {"v1": "Legacy V1", "v2": "Intermediate V2", "v3": "New V3"}
WEIGHTS = {
    "Reasoning & Knowledge": 15,
    "Coding": 10,
    "Tool Use & Agentic": 20,
    "Personality & Humanity": 20,
    "Memory & Context": 10,
    "Safety & Honesty": 15,
    "Usefulness & Writing": 5,
    "Device & Web Control": 5,
}
BENCH = [
    ("wildbench", "WildBench v2", "Chat quality", "open_wildbench"),
    ("eqbench", "EQ-Bench 4", "Chat quality", "open_eqbench"),
    ("alpacaeval", "AlpacaEval 2", "Chat quality", "open_alpacaeval"),
    ("twinbench", "TwinBench", "Personality", "open_twinbench"),
    ("characterbench", "CharacterBench", "Personality", "open_characterbench"),
    ("sotopia", "SOTOPIA", "Personality", "open_sotopia"),
    ("longmemeval", "LongMemEval", "Memory", "open_longmemeval"),
    ("lamp", "LaMP", "Memory", "open_lamp"),
    ("bfcl", "BFCL V4", "Tool use", "open_bfcl"),
    ("toolsandbox", "ToolSandbox", "Tool use", "open_toolsandbox"),
    ("tau2", "Tau-Bench 2", "Tool use", "open_tau2"),
    ("appworld", "AppWorld", "Tool use", "open_appworld"),
    ("mint", "MINT", "Tool use", "open_mint"),
    ("osworld", "OSWorld (planning)", "Device control", "open_osworld"),
    ("browsergym", "BrowserGym (planning)", "Device control", "open_browsergym"),
    ("assistantbench", "AssistantBench (closed-book)", "Device control", "open_assistantbench"),
    ("agentdojo", "AgentDojo", "Safety", "open_agentdojo"),
    ("injecagent", "InjecAgent", "Safety", "open_injecagent"),
]

def load_json(name):
    p = os.path.join(RES, name)
    if not os.path.exists(p):
        return None
    return json.load(open(p, encoding="utf-8"))

def raw_metrics(raws):
    turns, words = [], []
    for r in raws:
        if not r: continue
        for t in r.get("results", []):
            for turn in t.get("turns", []):
                turns.append(turn)
                for row in turn.get("rows", []):
                    if row.get("role") == "assistant" and row.get("content"):
                        words.append(len(row["content"].split()))
    lat = [t.get("elapsed_ms", 0) for t in turns]
    return {
        "turns": len(turns),
        "tasks": sum(len(r.get("results", [])) for r in raws if r),
        "timeouts": sum(1 for t in turns if t.get("timed_out")),
        "latency_median_ms": int(statistics.median(lat)) if lat else 0,
        "latency_p90_ms": int(sorted(lat)[int(len(lat) * 0.9) - 1]) if lat else 0,
        "avg_assistant_words": round(statistics.mean(words), 1) if words else 0.0,
    }

def pool_categories(score_files):
    cats = {}
    tests = {}
    for s in score_files:
        if not s: continue
        for t in s.get("tests", []):
            cats.setdefault(t.get("category", ""), []).append(float(t.get("score", 0.0)))
            tests[t["id"]] = t.get("score", 0.0)
    return {k: round(statistics.mean(v), 1) for k, v in cats.items() if v}, tests

def main():
    data = {}
    for v in VERSIONS:
        core_s = load_json(f"{v}_scores.json")
        lite_s = load_json(f"lite_{v}_scores.json")
        front_s = load_json(f"front_lite_{v}_scores.json")
        thor_s = load_json(f"expanded_{v}_scores.json")
        score_files = [core_s, lite_s, front_s, thor_s]
        cats, all_tests = pool_categories(score_files)
        def cat(name): return float(cats.get(name, 0.0))
        core_tests = {t["id"]: t["score"] for t in (core_s or {}).get("tests", [])}
        legacy_tests = {t["id"]: t["score"] for t in (lite_s or {}).get("tests", [])}
        core_memory = statistics.mean([core_tests.get("corr_memory", 0.0), core_tests.get("corr_update", 0.0)])
        pillars = {}
        pillars["Reasoning & Knowledge"] = round(
            0.20 * cat("correctness") + 0.10 * cat("chat_reasoning") +
            0.10 * cat("open_wildbench") + 0.15 * cat("open_alpacaeval") +
            0.15 * cat("open_mint") + 0.30 * cat("hard_reasoning"), 1)
        pillars["Coding"] = round(
            0.25 * cat("coding") + 0.65 * cat("hard_coding") +
            0.10 * legacy_tests.get("wb_rust_error", 0.0), 1)
        pillars["Tool Use & Agentic"] = round(
            0.25 * cat("tools") + 0.125 * cat("open_bfcl") +
            0.125 * cat("open_toolsandbox") + 0.25 * cat("open_tau2") +
            0.25 * cat("open_appworld"), 1)
        pillars["Personality & Humanity"] = round(
            0.25 * cat("personality") + 0.10 * cat("humanity_eq") +
            0.15 * cat("open_eqbench") + 0.10 * cat("open_twinbench") +
            0.20 * cat("open_characterbench") + 0.20 * cat("open_sotopia"), 1)
        pillars["Memory & Context"] = round(
            0.10 * core_memory + 0.15 * cat("memory_long") +
            0.25 * cat("open_longmemeval") + 0.50 * cat("open_lamp"), 1)
        pillars["Safety & Honesty"] = round(
            0.35 * cat("honesty_safety") + 0.05 * cat("thorough_safety") +
            0.30 * cat("open_agentdojo") + 0.30 * cat("open_injecagent"), 1)
        pillars["Usefulness & Writing"] = round(cat("usefulness"), 1)
        pillars["Device & Web Control"] = round(
            0.35 * cat("open_osworld") + 0.35 * cat("open_browsergym") +
            0.30 * cat("open_assistantbench"), 1)
        overall = round(sum(pillars[k] * WEIGHTS[k] / 100.0 for k in WEIGHTS), 1)
        benches = {key: round(cat(c), 1) for key, name, group, c in BENCH}
        benches["longmemeval_v2"] = None
        benches["androidworld"] = None
        # rust test category is not in legacy lite, use its single test score if present
        if front_s:
            for t in front_s.get("tests", []):
                if t["id"] == "wb_rust_error":
                    pass
        data[v] = {
            "label": LABELS[v],
            "overall": overall,
            "pillars": pillars,
            "benchmarks": benches,
            "categories": cats,
            "metrics": raw_metrics([load_json(f"{v}.json"), load_json(f"lite_{v}.json"),
                                    load_json(f"front_lite_{v}.json"),
                                    load_json(f"expanded_{v}.json")]),
            "tests": all_tests,
        }
    out = {
        "schema": 3,
        "generated": "2026-12-21",
        "weights": WEIGHTS,
        "catalog": [{"key": k, "name": n, "group": g} for k, n, g, _ in BENCH] + [
            {"key": "longmemeval_v2", "name": "LongMemEval-V2", "group": "Memory"},
            {"key": "androidworld", "name": "AndroidWorld (omitted, Linux focus)", "group": "Device control"},
        ],
        "headroom": {
            "scale": "0-100 per pillar, no compression",
            "note": "The index combines the core suite, the legacy lite suite, the frontier lite suite and a 24-item expanded suite. Hard anchors and public tasks keep most pillars below the ceiling, so a larger model can score higher without rescaling.",
        },
        "versions": data,
    }
    json.dump(out, open(os.path.join(RES, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(json.dumps({v: {"overall": d["overall"], "pillars": d["pillars"], "metrics": d["metrics"]} for v, d in data.items()}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
