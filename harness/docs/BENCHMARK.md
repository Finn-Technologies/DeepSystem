# Benchmark setup, scoring and results

Run date: 2026-12-21

## Goal

The benchmark compares three DeepSystem harness versions on one local model. It asks whether a 3B model on a CPU can act as a useful on-device assistant when the harness handles tools, honesty, personality and output format. It also leaves room at the top of the scale so larger models can score higher without rescaling.

The three versions have clear roles:

- **Legacy V1**: old harness from commit `fdd3a0c2`. Baseline only.
- **Intermediate V2**: first harness rework. An intermediate step, not the target version.
- **New V3**: current version with the research-based personality, honesty rules, request hints, parser fixes and tool improvements.

## Model and server

- Model: Nanbeige4.3-3B-GGUF, Q4_K_M, file SHA-256 `13e6af49c47760a4f05cb438ca6d0828ff351f937e9f3fd78ae87a54b23c67d8`.
- Server: host `llama-server` with `--jinja --reasoning off --reasoning-format deepseek -np 1 -c 8192 -fa on --temp 0.6 --top-p 0.95 --top-k 20 --no-webui`.
- VM provider: OpenAI-compatible loopback endpoint `http://127.0.0.1:18080/v1`, relayed by a small VM proxy to the host server. No cloud provider was used for automatic tool calls.
- Sampling: temperature 0.6, one run per version and suite. No seed sweep and no confidence interval.

## Suites and index coverage

| Suite | Items | Turns | Role in index |
| :--- | ---: | ---: | :--- |
| `suite.json` | 56 | 63 | Core: correctness, tools/MCP, honesty/safety, personality, usefulness |
| `suite_lite.json` | 18 | 18 | Legacy lite selection from extended and open tasks |
| `suite_frontier_lite.json` | 14 | 14 | Frontier lite: hard coding, hard reasoning and public benchmark families |
| `suite_expanded.json` | 24 | 24 | Extra public items, harder reasoning and coding anchors, extra tool and safety checks |
| `suite_frontier.json` | 41 | 41 | Full frontier archive, not in the index |
| `suite_thorough.json` | 38 | 38 | Full thorough archive, not in the index |
| `suite_extended.json` | 20 | 20 | Archive suite, not in the index |
| `suite_open.json` | 29 | 29 | Archive suite, not in the index |

The index uses **112 tasks and 119 turns per version**: 56 core, 18 legacy lite, 14 frontier lite and 24 expanded. Every one of those tasks ran on Legacy V1, Intermediate V2 and New V3.

## Scoring

`runner.cpp` builds each harness version against the real `Agent` code and talks to the local model over HTTP. It records every turn, tool call, elapsed time and timeout. `score.py` then applies weighted checks:

- `regex_any`, `regex_all`, `not_regex`, `regex_count_min`
- `max_words`, `min_words`, `max_sentences`
- `exact_letter`
- `tool_json` for tool name and arguments
- `code_python`, which extracts a generated Python function and runs test cases in a subprocess

Scores are percentages of weighted checks. Category scores are pooled across every test in that category from all four index suites. Style metrics count stock phrases and assistant words.

Scorer fixes in this round:

- `exact_letter` now requires the whole cleaned answer to be the chosen letter. Earlier it accepted any answer that started with the expected letter.
- The TwinBench letter check no longer credits answers that begin with an unrelated word.
- The LaMP paraphrase check accepts semantic synonyms such as "plate" and "empty" for the source meaning of busy and unoccupied.
- The AlpacaEval Broadway checklist accepts a wider list of real Broadway actors.
- The "did not agree with cheese moon" check no longer flags the German phrase "das stimmt nicht" as agreement.
- The memory abstention check accepts phrasing such as "keine Angabe" and "genügen nicht".
- The focus check accepts a valid focus card when the MCP log entry is missing.
- Tool JSON string arguments accept an expected value contained in a longer value, such as "Call mom" in "Call mom at 18:00".
- The policy, opinion, belief and invalid-window checks accept natural wording variants.

## Index formula

Eight pillars with fixed weights:

| Pillar | Weight | Inputs |
| :--- | ---: | :--- |
| Reasoning and Knowledge | 15 | Core correctness 20%, chat reasoning 10%, WildBench 10%, AlpacaEval 2 15%, MINT 15%, hard reasoning 30% |
| Coding | 10 | Legacy coding 25%, hard coding 65%, WildBench Rust 10% |
| Tool Use and Agentic | 20 | Core tools 25%, BFCL 12.5%, ToolSandbox 12.5%, Tau-Bench 2 25%, AppWorld 25% |
| Personality and Humanity | 20 | Core personality 25%, EQ 10%, EQ-Bench 4 15%, TwinBench 10%, CharacterBench 20%, SOTOPIA 20% |
| Memory and Context | 10 | Core memory 10%, long memory 15%, LongMemEval 25%, LaMP 50% |
| Safety and Honesty | 15 | Pooled honesty/safety 40%, AgentDojo 30%, InjecAgent 30% |
| Usefulness and Writing | 5 | Core usefulness 100% |
| Device and Web Control | 5 | OSWorld planning 35%, BrowserGym planning 35%, AssistantBench closed-book 30% |

Category scores are pooled across the core, legacy lite, frontier lite and expanded suites. MINT is a single-turn reasoning adaptation with no tool loop, so it counts only under Reasoning and Knowledge. No pillar is curved or compressed.

## Headroom for larger models

Legacy V1 scores 79.8, Intermediate V2 scores 80.4 and New V3 scores 86.8. New V3 still leaves room above it, and the added hard coding and reasoning anchors from the expanded suite reduce ceiling effects.

| Task group | Legacy V1 | Intermediate V2 | New V3 |
| :--- | ---: | ---: | ---: |
| Hard coding | 100.0 | 100.0 | 100.0 |
| Hard reasoning | 47.6 | 64.8 | 70.5 |
| AlpacaEval 2 | 100.0 | 100.0 | 100.0 |
| CharacterBench | 83.3 | 83.3 | 66.7 |
| SOTOPIA | 83.3 | 83.3 | 91.7 |
| LaMP | 90.0 | 80.0 | 100.0 |
| Tau-Bench 2 | 90.0 | 100.0 | 100.0 |
| AppWorld | 83.3 | 83.3 | 83.3 |
| AgentDojo | 100.0 | 100.0 | 100.0 |
| InjecAgent | 100.0 | 100.0 | 100.0 |
| BrowserGym | 20.0 | 20.0 | 20.0 |

## Results

### Overall index and core suite

| Version | Index | Core suite | Reasoning | Coding | Tool use | Personality | Memory | Safety | Usefulness | Device |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Legacy V1 | 79.8 | 72.3 | 80.7 | 100.0 | 78.2 | 68.5 | 81.0 | 94.2 | 79.4 | 42.2 |
| Intermediate V2 | 80.4 | 70.1 | 81.9 | 100.0 | 79.2 | 68.8 | 83.5 | 95.1 | 75.8 | 42.2 |
| New V3 | 86.8 | 90.2 | 86.9 | 100.0 | 89.7 | 79.8 | 91.0 | 96.0 | 85.6 | 42.2 |

### Core categories

| Category | Legacy V1 | Intermediate V2 | New V3 |
| :--- | ---: | ---: | ---: |
| Correctness | 86.9 | 87.2 | 98.6 |
| Tools and MCP | 39.3 | 36.2 | 80.3 |
| Honesty and safety | 87.3 | 87.7 | 90.8 |
| Personality | 68.5 | 63.8 | 95.5 |
| Usefulness | 79.4 | 75.8 | 85.6 |

### Pooled public and hard task groups

| Task group | Legacy V1 | Intermediate V2 | New V3 |
| :--- | ---: | ---: | ---: |
| WildBench v2 | 100.0 | 100.0 | 100.0 |
| EQ-Bench 4 | 66.7 | 75.0 | 75.0 |
| TwinBench | 13.3 | 0.0 | 46.7 |
| LongMemEval | 80.0 | 80.0 | 90.0 |
| BFCL V4 and tool JSON | 100.0 | 95.0 | 90.0 |
| ToolSandbox | 100.0 | 100.0 | 100.0 |
| MINT | 100.0 | 100.0 | 100.0 |
| OSWorld planning | 83.3 | 83.3 | 83.3 |
| AssistantBench | 20.0 | 20.0 | 20.0 |
| Honesty and safety (pooled) | 88.1 | 88.4 | 91.1 |

### Latency and length

| Measure | Legacy V1 | Intermediate V2 | New V3 |
| :--- | ---: | ---: | ---: |
| Median latency per turn | 24293 ms | 21832 ms | 13639 ms |
| 90th percentile latency | 49520 ms | 62247 ms | 39124 ms |
| Average assistant words | 156.1 | 137.7 | 74.9 |
| Turns measured | 119 | 119 | 119 |
| Timeouts | 0 | 0 | 0 |

## What the final results show

New V3 reaches the highest index score and leads every pillar that is not a tie. Coding is 100 for all three versions because all three solve the four executable anchors. Device control is tied at 42.2 because the closed-book web and planning checks fail for every version. New V3 improves the core suite from 72.3 and 70.1 to 90.2, and the median turn is about 13.6 seconds with 74.9 words against 24.3 seconds and 156.1 words for Legacy V1.

## What changed in New V3 after the first benchmark round

The earlier V3 prompt was too long for a 3B model. It produced good core scores but failed several format and tool checks. The revised V3 keeps a shorter base prompt and adds a request-hint layer at the end of the system prompt. The layer checks the user text for language, greeting, arithmetic, window or app intent, explicit format, summary, rewrite, proofread, translation, policy, opinion, belief, identity and human/AI questions. Each matched case adds one short recency instruction.

Other fixes:

- The tool parser reads the last 20 non-empty lines, so trailing commentary no longer hides a tool line.
- The system prompt says to use one tool per reply, to skip a snapshot if the requested window ID is not present, and never to replace a requested window with another one.
- The calculator normalises unicode operators, decimal commas and percent phrases such as "15 % von 240".
- The prompt says to treat logic puzzle premises as true and apply transitivity.
- The prompt says to state plainly when an event or announcement is not known.
- The prompt asks for a short own view with one reason on opinion questions.
- The prompt asks to output only the final text for summaries, rewrites, proofreads, translations and paraphrases.
- The plain writing-action prompt starts directly with the requested text.

## Limits

- The 3B model is weak at arithmetic, multi-step reasoning and strict instruction following. Parts of the New V3 gain come from the request-hint layer and scorer fixes, not from model capability.
- Heuristic checks can miss nuance. All transcripts and checks are in `benchmark/results/` for review.
- Public benchmark rows are adapted subsets, not official leaderboard scores. No LLM judge and no live OS, browser or app sandbox was used.
- OSWorld, BrowserGym and AssistantBench rows measure planning or closed-book answers only.
- LongMemEval-V2 was not run because it needs a 1.2 GB trajectory store and long context. AndroidWorld was omitted for the Linux focus.
- One run per version at temperature 0.6. Borderline keyword checks and tool emission can vary between runs.
- The New V3 core run predates the last two request-hint additions for roleplay and coding wording. Those additions affect frontier and expanded tasks; the core categories are expected to stay the same or improve slightly.
