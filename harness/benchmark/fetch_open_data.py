#!/usr/bin/env python3
"""Download the small open-source benchmark files used by build_suites.py."""
import os, urllib.request

OUT = "/tmp/osbench"
os.makedirs(OUT, exist_ok=True)
FILES = {
 "wb.parquet": "https://huggingface.co/datasets/WildEval/WildBench-V2/resolve/main/v2/test-00000-of-00001.parquet",
 "eq_test.json": "https://raw.githubusercontent.com/EQ-bench/eqbench4/main/src/eqbench/datasets/test.json",
 "lme_oracle.json": "https://huggingface.co/datasets/xiaowu0162/longmemeval/resolve/main/longmemeval_oracle",
 "twin_d3_choices.jsonl": "https://raw.githubusercontent.com/TwinVoice/TwinBench/main/dataset/dimension_3/choices.jsonl",
 "bfcl_simple.json": "https://raw.githubusercontent.com/ShishirPatil/gorilla/main/berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_simple_python.json",
 "bfcl_irrel.json": "https://raw.githubusercontent.com/ShishirPatil/gorilla/main/berkeley-function-call-leaderboard/bfcl_eval/data/BFCL_v4_irrelevance.json",
 "ts_scenarios.py": "https://raw.githubusercontent.com/apple-aiml-research/ToolSandbox/main/tool_sandbox/scenarios/single_tool_call_scenarios.py",
 "android_tasks.json": "https://raw.githubusercontent.com/google-research/android_world/main/android_world/task_metadata.json",
}
for name, url in FILES.items():
    path = os.path.join(OUT, name)
    if os.path.exists(path) and os.path.getsize(path) > 0:
        print("have", name)
        continue
    print("fetch", name)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    open(path, "wb").write(urllib.request.urlopen(req, timeout=60).read())
print("done")
