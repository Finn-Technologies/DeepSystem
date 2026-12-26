#!/usr/bin/env python3
"""Fill result numbers in README.md and docs/BENCHMARK.md from results/index.json."""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
idx = json.load(open(os.path.join(HERE, "results", "index.json"), encoding="utf-8"))
V = idx["versions"]
def core(v):
    return json.load(open(os.path.join(HERE, "results", f"{v}_scores.json"), encoding="utf-8"))["overall"]
def fmt(x): return f"{x:.1f}"
tokens = {}
for v in ["v1", "v2", "v3"]:
    u = v.upper(); n = v[1]
    tokens[f"__{u}_INDEX__"] = fmt(V[v]["overall"])
    tokens[f"__{u}_CORE__"] = fmt(core(v))
    tokens[f"__{u}_LAT__"] = f'{V[v]["metrics"]["latency_median_ms"]/1000:.1f}'
    tokens[f"__{u}_WORDS__"] = fmt(V[v]["metrics"]["avg_assistant_words"])
    for suffix, pillar in [("R","Reasoning & Knowledge"),("C","Coding"),("T","Tool Use & Agentic"),
                           ("P","Personality & Humanity"),("M","Memory & Context"),
                           ("S","Safety & Honesty"),("U","Usefulness & Writing"),("D","Device & Web Control")]:
        tokens[f"__{u}_{suffix}__"] = fmt(V[v]["pillars"].get(pillar, 0.0))
    tokens[f"__LAT{n}__"] = str(V[v]["metrics"]["latency_median_ms"])
    tokens[f"__P90{n}__"] = str(V[v]["metrics"]["latency_p90_ms"])
    tokens[f"__W{n}__"] = fmt(V[v]["metrics"]["avg_assistant_words"])
    tokens[f"__N{n}__"] = str(V[v]["metrics"]["turns"])
    tokens[f"__TO{n}__"] = str(V[v]["metrics"]["timeouts"])
    for cat, val in V[v]["categories"].items():
        key = re.sub(r"[^a-z0-9]+", "_", cat.lower())
        tokens[f"__CAT_{key}_{v}__"] = fmt(val)
    core_cats = json.load(open(os.path.join(HERE, "results", f"{v}_scores.json"), encoding="utf-8"))["categories"]
    for label, key in [("C","correctness"),("T","tools"),("H","honesty_safety"),("P","personality"),("U","usefulness")]:
        tokens[f"__{label}{n}__"] = fmt(core_cats.get(key, 0.0))
for path in ["README.md", os.path.join("docs", "BENCHMARK.md")]:
    fp = os.path.join(ROOT, path)
    s = open(fp, encoding="utf-8").read()
    for k, val in sorted(tokens.items(), key=lambda kv: -len(kv[0])):
        s = s.replace(k, val)
    open(fp, "w", encoding="utf-8").write(s)
left = []
for path in ["README.md", os.path.join("docs", "BENCHMARK.md")]:
    s = open(os.path.join(ROOT, path), encoding="utf-8").read()
    left += re.findall(r"__[A-Za-z0-9_]+__", s)
print("filled; left", left[:10])
