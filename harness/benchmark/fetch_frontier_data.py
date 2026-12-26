#!/usr/bin/env python3
"""Download raw inputs used by build_frontier.py into /tmp/osbench."""
import os, urllib.request

OUT = "/tmp/osbench"
os.makedirs(OUT, exist_ok=True)
FILES = {
 "alpaca_eval.json": "https://huggingface.co/datasets/tatsu-lab/alpaca_eval/resolve/main/alpaca_eval.json",
 "char_humanlike.json": "https://raw.githubusercontent.com/thu-coai/CharacterBench/main/eval_data/raw_data/human_likeness_test.json",
 "lamp7_q.json": "https://ciir.cs.umass.edu/downloads/LaMP/LaMP_7/dev/dev_questions.json",
 "lamp7_out.json": "https://ciir.cs.umass.edu/downloads/LaMP/LaMP_7/dev/dev_outputs.json",
 "tau_airline_tasks.json": "https://huggingface.co/datasets/HuggingFaceH4/tau2-bench-data/resolve/main/domains/airline/tasks.json",
 "tau_policy.md": "https://huggingface.co/datasets/HuggingFaceH4/tau2-bench-data/resolve/main/domains/airline/policy.md",
 "appworld_samples.json": "https://huggingface.co/datasets/LukaszTP/AppWorld-Tasks/resolve/main/samples.json",
 "ab_dev.jsonl": "https://huggingface.co/datasets/AssistantBench/AssistantBench/resolve/main/assistant_bench_v1.0_dev.jsonl",
 "webarena.json": "https://raw.githubusercontent.com/web-arena-x/webarena/main/config_files/test.raw.json",
 "ad_tiny.json": "https://huggingface.co/datasets/Genteki/agentdojo_tiny/resolve/main/dataset.json",
 "injec.json": "https://raw.githubusercontent.com/uiuc-kang-lab/InjecAgent/main/data/test_cases_dh_base.json",
 "lmev2_questions.jsonl": "https://huggingface.co/datasets/xiaowu0162/longmemeval-v2/resolve/main/questions.jsonl",
}
for name, url in FILES.items():
    path = os.path.join(OUT, name)
    if os.path.exists(path) and os.path.getsize(path) > 0:
        print("have", name)
        continue
    print("fetch", name)
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    open(path, "wb").write(urllib.request.urlopen(req, timeout=90).read())
# SOTOPIA preview: first 500 KB contains enough valid episodes for 3 samples
soto = os.path.join(OUT, "sotopia.jsonl")
if not os.path.exists(soto) or os.path.getsize(soto) < 1000:
    req = urllib.request.Request("https://huggingface.co/datasets/cmu-lti/sotopia/resolve/main/sotopia_episodes_v1_hf.jsonl",
                                 headers={"User-Agent": "Mozilla/5.0", "Range": "bytes=0-500000"})
    open(soto, "wb").write(urllib.request.urlopen(req, timeout=60).read())
for sub in ["gsm8k", "math", "hotpotqa", "theoremqa"]:
    path = os.path.join(OUT, f"mint_{sub}.jsonl")
    if os.path.exists(path) and os.path.getsize(path) > 0:
        print("have", f"mint_{sub}.jsonl")
        continue
    url = f"https://raw.githubusercontent.com/xingyaoww/mint-bench/main/data/processed/{sub}/test_prompts.json"
    print("fetch", f"mint_{sub}.jsonl")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    open(path, "wb").write(urllib.request.urlopen(req, timeout=60).read())
print("done")
