# DeepSystem Harness Study

This folder holds the DeepSystem harness comparison for FinnOS. It contains the three harness versions, the benchmark suites and raw results, the research notes and the generated overview page.

## Layout

```text
harness-neu/
├── README.md
├── docs/
│   ├── RESEARCH.md              English summary of 27 sources
│   ├── RESEARCH_DE.md           Longer German source notes
│   ├── VERSIONS.md              What changed in V1, V2 and V3
│   ├── OPEN_BENCHMARKS.md       Public benchmark adaptation and limits
│   └── BENCHMARK.md             Setup, scoring, index and results
├── report/
│   ├── index.html               Static report page, generated from index.json
│   ├── preview.png              Screenshot of the page
│   └── generate_page.py         Page generator
├── versions/
│   ├── alt-harness-v1/          Legacy V1 from commit fdd3a0c2
│   ├── harness-v2/              Intermediate V2, an intermediate step
│   └── personality-v3/          New V3, the current version
└── benchmark/
    ├── suite.json               56 scenarios, 63 turns, five core categories
    ├── suite_extended.json      20 added scenarios
    ├── suite_open.json          29 adapted public benchmark tasks
    ├── suite_frontier.json      41 hard and public frontier tasks
    ├── suite_frontier_lite.json 14-item quick frontier subset
    ├── suite_expanded.json      24 extra public and hard tasks used in the index
    ├── suite_thorough.json      38-item full thorough archive
    ├── suite_lite.json          18 legacy tasks used in the index
    ├── build_suites.py          Builds the legacy extended and open suites
    ├── build_frontier.py        Builds the frontier suite from public data
    ├── build_thorough.py        Builds the 38-item thorough suite
    ├── fetch_open_data.py       Downloads legacy public inputs
    ├── fetch_frontier_data.py   Downloads frontier public inputs
    ├── runner.cpp               Headless runner around the real agent code
    ├── bench-mcp.py             Deterministic local MCP fixture
    ├── score.py                 Checks, category scores and style metrics
    ├── compute_index.py         Builds results/index.json
    └── results/                 Raw transcripts, scores and index.json
```

## The three versions

V1 is the old prompt and parser. V2 adds a compact harness prompt, reasoning filtering, a local tool loop for loopback and CoreAI providers, and tolerant parsing. V3 keeps the V2 mechanics and adds behavioural identity, anti-sycophancy rules, clearer uncertainty language and parser fixes found in the first benchmark round.

| Feature | Legacy V1 | Intermediate V2 | New V3 |
| :--- | :--- | :--- | :--- |
| Default personality | "Thoughtful, practical and concise." | "Direct, warm and practical..." | calm, direct and warm, plain words, no flattery, no human pretence |
| Tool loop | none | snapshot and calc, max 2 steps | same as V2 |
| History budget | 10,000 chars | 6,000 chars local, 10,000 API | same as V2 |
| Directive parsing | exact last line | last line with allowlist | last 20 non-empty lines with allowlist |
| Writing actions | general prompt | general prompt | short output-only prompt |
| Format and notes rules | none | none | use supplied notes; follow requested format and tool arguments |

The version folders hold the relevant source files. The complete repository files live in `finn os`. `docs/VERSIONS.md` lists the changes in detail.

## What V3 changed

1. The default identity describes behaviour in plain sentences instead of a list of adjectives.
2. The prompt tells the model to test claims rather than agree, to name missing facts and to avoid invented numbers, sources or tool results.
3. The prompt asks for short everyday answers, a brief acknowledgement before advice, and no stock phrases, headings, emoji or meta notes.
4. A short request-hint layer adds recency rules for language, format, logic, opinion, rewrite, proofread, policy and tool use. It gives small models the exact constraint without repeating a long rule list.
5. The parser scans the last twenty non-empty lines for directives. Snapshot text includes window IDs and app counts. Calculator output is marked exact and local, and percentage expressions are normalised.
6. Writing actions use a short prompt and return only the requested text.
7. A final identity anchor keeps name and tone stable across turns.

The model weights and UI were not changed. Automatic tool use stays on loopback and CoreAI providers only.

## Benchmark scope

The study uses selected subsets of the requested public benchmarks. The final index covers 112 tasks and 119 turns per version: 56 core tasks, 18 legacy lite tasks, 14 frontier lite tasks and 24 expanded tasks. The core suite covers correctness, tools and MCP, honesty and safety, personality and usefulness. The legacy lite suite covers WildBench v2, EQ-Bench 4, TwinBench, LongMemEval, BFCL V4, ToolSandbox and OSWorld. The frontier lite suite covers hard coding, hard reasoning, AlpacaEval 2, CharacterBench, SOTOPIA, LaMP, Tau-Bench 2, AppWorld, MINT, BrowserGym, AssistantBench, AgentDojo and InjecAgent. The expanded suite adds harder reasoning and coding anchors, more public questions and extra safety and tool tasks. The 41-item frontier suite and the 38-item thorough suite stay in the folder as larger archives.

The full upstream datasets contain thousands of questions and several live environments. Running them all would take days on this CPU and would not fit the three-hour budget. `docs/OPEN_BENCHMARKS.md` lists the upstream size, the adapted count and the limits for every family. AndroidWorld was left out because the target platform is Linux desktop. LongMemEval-V2 needs a 1.2 GB trajectory store and was not run.

## Results

Index weights: Reasoning and Knowledge 15, Coding 10, Tool Use and Agentic 20, Personality and Humanity 20, Memory and Context 10, Safety and Honesty 15, Usefulness and Writing 5, Device and Web Control 5.

| Version | Index | Core suite | Median latency | Average words |
| :--- | ---: | ---: | ---: | ---: |
| Legacy V1 | 79.8 | 72.3 | 24.3 s | 156.1 |
| Intermediate V2 | 80.4 | 70.1 | 21.8 s | 137.7 |
| New V3 | 86.8 | 90.2 | 13.6 s | 74.9 |

New V3 leads overall and on reasoning, tool use, personality, memory, safety, writing and latency. Coding and device control are tied with the other versions. Legacy V1 and Intermediate V2 remain lower. The full tables, including the headroom table for larger models, are in `docs/BENCHMARK.md` and `report/index.html`.

## Reproduce

```sh
# Host model server on port 18080
llama-server -m ~/models/nanbeige/Nanbeige4.3-3B-Q4_K_M.gguf --alias nanbeige4.3-3b \
  --jinja --reasoning off --reasoning-format deepseek -t 8 -np 1 -c 8192 -fa on \
  --temp 0.6 --top-p 0.95 --top-k 20 --no-webui

# Build and run one harness in the VM
cmake -S /mnt/hostshare/bench -B /tmp/bench-v3 -G Ninja \
  -DFSRC=/mnt/hostshare/bench/src_v3 -DBENCH_RUNNER=/mnt/hostshare/bench/runner.cpp
cmake --build /tmp/bench-v3 -j4
/tmp/bench-v3/bench_runner --suite /mnt/hostshare/bench/suite.json \
  --out /mnt/hostshare/bench/out/v3.json --endpoint http://127.0.0.1:18080/v1 \
  --model nanbeige4.3-3b --mcp /mnt/hostshare/bench/bench-mcp.py --label v3

# Score and rebuild the index page
python3 benchmark/score.py benchmark/results/v3.json benchmark/results/v3_scores.json
python3 benchmark/compute_index.py
python3 report/generate_page.py
```

## Files to start with

- Overview page: `report/index.html`
- Results and method: `docs/BENCHMARK.md`
- Public benchmark list: `docs/OPEN_BENCHMARKS.md`
- Version differences: `docs/VERSIONS.md`
- Research mapping: `docs/RESEARCH.md`
- Raw data: `benchmark/results/`
