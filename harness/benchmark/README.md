# Benchmark tools

This folder holds the runnable benchmark for the DeepSystem harness. Method and results are in `../docs/BENCHMARK.md`.

## Files

- `suite.json`: 56 scenarios and 63 turns in correctness, tools, honesty/safety, personality and usefulness.
- `suite_extended.json`, `suite_open.json`, `suite_frontier.json`, `suite_lite.json`, `suite_frontier_lite.json`, `suite_expanded.json`, `suite_thorough.json`: added and selected suites.
- `build_suites.py`, `build_frontier.py`, `build_thorough.py`: builders that turn downloaded public data into fixed suite JSON.
- `fetch_open_data.py`, `fetch_frontier_data.py`: download scripts for the public inputs.
- `runner.cpp`: headless Qt runner. It creates a real `Agent` for one harness version, runs every turn, waits for completion, and writes transcript, status, latency and MCP calls as JSON. Per-turn timeout is 120 seconds.
- `bench-mcp.py`: deterministic MCP stdio fixture. `system_snapshot` returns one window (`id=12`, app `Notes`, title `Weekly plan`) and two apps (`Notes`, `Files`). `desktop_actions` accepts only `focus` on ID 12. Calls are logged through `BENCH_MCP_LOG` and `/tmp/deepsys-mcp-fixture.log`.
- `CMakeLists.txt`: builds `bench_runner` against one source tree with `-DFSRC=...`. V2 and V3 compile `harness.cpp`; V1 does not.
- `score.py`: weighted check scoring, category scores, style metrics and latency statistics.
- `compute_index.py`: builds `results/index.json` from the score files.
- `fill_docs.py`: writes result numbers from `index.json` into the README and benchmark doc.
- `fill_docs.py`: fills result numbers from `index.json` into the README and benchmark doc.
- `results/`: raw runs, logs, score files and `index.json`.

## Build and run in the FinnOS VM

```sh
cmake -S /mnt/hostshare/bench -B /tmp/bench-v3 -G Ninja \
  -DFSRC=/mnt/hostshare/bench/src_v3 \
  -DBENCH_RUNNER=/mnt/hostshare/bench/runner.cpp
cmake --build /tmp/bench-v3 -j4

/tmp/bench-v3/bench_runner \
  --suite /mnt/hostshare/bench/suite_frontier_lite.json \
  --out /mnt/hostshare/bench/out/front_lite_v3.json \
  --endpoint http://127.0.0.1:18080/v1 \
  --model nanbeige4.3-3b \
  --mcp /mnt/hostshare/bench/bench-mcp.py \
  --label front_lite_v3

python3 score.py results/front_lite_v3.json results/front_lite_v3_scores.json
```

Use `--filter id1,id2` to run single scenarios.

## Notes

- The runner uses a temporary `QSettings` path so the VM user settings stay untouched and each version loads its own code defaults for name and personality.
- The runner does not change the app chat history. Actions such as `OPEN:` are recorded in the reply metadata and not executed.
- Scoring is heuristic and repeatable. Transcripts are kept next to the scores for review.
