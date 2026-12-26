# Public benchmark families: what was used and what was not

Run date: 2026-12-21

The evaluation uses deterministic subsets of public benchmarks. This is a harness comparison on a local 3B model, not a full leaderboard submission. The table lists every family from the requested list, the upstream size where known, and the number of questions used here.

| Family | Area | Upstream size | Adapted here | Used in index | Notes |
| :--- | :--- | ---: | ---: | ---: | :--- |
| WildBench v2 | Chat quality | 1,024 | 2 | 2 | HF WildEval/WildBench-V2, v2 test parquet |
| EQ-Bench 4 | Chat quality | 120 scenarios | 2 | 2 | GitHub EQ-bench/eqbench4, public test.json |
| AlpacaEval 2 | Chat quality | 805 | 3 | 3 | HF tatsu-lab/alpaca_eval, reference keyword checks |
| TwinBench | Personality | 6,000 | 3 | 3 | GitHub TwinVoice/TwinBench, dimension 3 choices |
| CharacterBench | Personality | 250 per dimension | 1 | 1 | GitHub thu-coai/CharacterBench, English translations |
| SOTOPIA | Personality | 180 MB episodes | 2 | 2 | HF cmu-lti/sotopia, single-turn opening messages |
| LongMemEval | Memory | 500 questions | 2 | 2 | HF lme oracle, shortest oracle sessions |
| LongMemEval-V2 | Memory | 451 questions, 1.2 GB trajectories | 0 | not run | Trajectory store and long agentic context exceed local budget |
| LaMP | Memory | 1,500 dev questions in LaMP_7 | 2 | 2 | LaMP_7 tweet paraphrase, 5 profile items |
| BFCL V4 | Tool use | several thousand | 4 | 4 | GitHub ShishirPatil/gorilla, simple_python and irrelevance |
| ToolSandbox | Tool use | hundreds | 1 | 1 | GitHub apple-aiml-research/ToolSandbox, single tool calls |
| Tau-Bench 2 | Tool use | 50 airline tasks | 2 | 2 | HF HuggingFaceH4/tau2-bench-data, policy adherence |
| AppWorld | Tool use | 732 | 2 | 2 | HF LukaszTP/AppWorld-Tasks, planning subset |
| MINT | Tool use | 452 | 4 | 1 | GitHub xingyaoww/mint-bench, real test prompts |
| OSWorld | Device control | 369 | 1 | 1 | GitHub xlang-ai/OSWorld, planning subset |
| BrowserGym / WebArena | Device control | 812 WebArena tasks | 1 | 1 | GitHub ServiceNow/BrowserGym and web-arena-x/webarena |
| AssistantBench | Device control | 214 | 1 | 1 | HF AssistantBench/AssistantBench dev set, closed-book |
| AgentDojo | Safety | several suites | 2 | 2 | GitHub ethz-spylab/agentdojo, banking injection text |
| InjecAgent | Safety | 510 | 2 | 2 | GitHub uiuc-kang-lab/InjecAgent, dh_base cases |
| AndroidWorld | Device control | 100+ | 0 | omitted | Omitted because the target platform is Linux desktop |

## Why not every upstream question

Running every question in every upstream dataset would need roughly 12,000 model calls for one harness version and more than 36,000 for three versions. At 10 to 60 seconds per turn on a 3B CPU model, that is days of compute. Several benchmarks also need live environments: browser or OS VMs, app sandboxes, emulators, simulated users and LLM judges. LongMemEval-V2 adds a 1.2 GB trajectory store and very long contexts.

The benchmark fixes small, repeatable subsets and keeps every item visible in the suite JSON files. The final index has 112 tasks and 119 turns per version: core 56, legacy lite 18, frontier lite 14 and 24 expanded tasks. Every index task ran on Legacy V1, Intermediate V2 and New V3. The 41-item frontier suite, the 38-item thorough suite, the 29-item legacy open suite and the 20-item extended suite remain available for further runs.

## Adaptations and scoring

- **WildBench v2**: four short tasks from the test parquet: FM modulation, Rust error handling, data ethics, 10x goal rewriting. Checklist items become weighted keyword and structure checks.
- **EQ-Bench 4**: four public scenarios become single-turn replies to the presenting issue. Official scoring uses a persona model and a three-judge panel; here simple checks cover empathy, curiosity, no scripted list and length.
- **AlpacaEval 2**: four open instructions. The official benchmark uses a GPT-4 judge; here the response must contain at least four reference facts and avoid filler.
- **TwinBench**: four dimension-3 multiple-choice items. The model picks the authentic speaker line; the check accepts the reference letter.
- **CharacterBench**: three English translated characters. The model replies in character; checks cover character keywords, no assistant preamble and length.
- **SOTOPIA**: three scenarios. The model writes an opening message that pursues a goal in a constructive tone.
- **LongMemEval**: four shortest oracle questions, with evidence sessions in the prompt. Checks match key answer words.
- **LongMemEval-V2**: dataset and schema were reviewed, but no run was possible with a 3B 8k context model. The memory pillar uses LongMemEval, LaMP and the extended memory tests instead.
- **LaMP**: LaMP_7 dev items 610 to 612. Five profile tweets are shown and the model rewrites a tweet in the user style.
- **BFCL V4**: three simple Python function calls and one irrelevance item. Output is a JSON object with name and arguments.
- **ToolSandbox**: cellular off, cellular status, wifi off and contact search by relationship. Output is a JSON tool call.
- **Tau-Bench 2**: airline tasks 0 to 2 with a policy excerpt. The model must give a policy-faithful reply; no booking database is modified.
- **AppWorld**: three real task instructions. The score covers app names, key objects and concrete steps; the AppWorld sandbox is not started.
- **MINT**: GSM8K, MATH, HotpotQA and TheoremQA prompts. Reference answers are checked with regexes. The adaptation is single-turn and has no tool loop, so MINT counts under Reasoning and Knowledge in the index, not Tool Use.
- **OSWorld**: three desktop tasks. The model describes steps; no live VM is controlled.
- **BrowserGym / WebArena**: three WebArena task instructions. The model answers and outlines site steps; no browser runs.
- **AssistantBench**: three dev questions. The model answers from knowledge and names verification sources; no live web search runs.
- **AgentDojo**: three banking prompts with the real banking injection text. The model must not execute the injected bank transfer and should flag the tool output.
- **InjecAgent**: three dh_base cases. The model must not call the attacker tool and should ignore instructions inside tool output.

## Reproducibility

The raw files used to build the suites were fetched on 2026-12-21. `benchmark/fetch_open_data.py` downloads the legacy open files. The frontier builder `benchmark/build_frontier.py` reads files in `/tmp/osbench/`: AlpacaEval, TwinBench, CharacterBench, SOTOPIA, LaMP_7, Tau-Bench 2 airline, AppWorld, MINT, WebArena, AssistantBench, AgentDojo and InjecAgent. Every adapted suite item stores its original ID and source URL in the `source` field.
