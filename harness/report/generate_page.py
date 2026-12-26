#!/usr/bin/env python3
"""Generate the DeepSystem Harness Index report page.

Layout study after Anthropic's model launch page: dark cinematic hero with a
stepped serif title and dotted contents, then a cream editorial article with a
narrow reading column and wide benchmark tables. All copy, data, charts and
palette values are local.
"""
import html
import json
import math
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BENCH = os.path.join(ROOT, "benchmark")
RES = os.path.join(BENCH, "results")
INDEX = os.path.join(RES, "index.json")
OUT = os.path.join(HERE, "index.html")

COLORS = {"v1": "#c46686", "v2": "#6a9bcc", "v3": "#5f704a"}
DOT_COLORS = {"v1": "#c46686", "v2": "#6a9bcc", "v3": "#788c5d"}

PILLAR_NOTES = {
    "Reasoning & Knowledge": "core correctness, chat reasoning, WildBench, AlpacaEval, MINT, hard reasoning",
    "Coding": "base coding, executable hard coding, WildBench Rust",
    "Tool Use & Agentic": "core tools, BFCL, ToolSandbox, Tau-Bench 2, AppWorld",
    "Personality & Humanity": "core personality, EQ, EQ-Bench 4, TwinBench, CharacterBench, SOTOPIA",
    "Memory & Context": "core memory, long memory, LongMemEval, LaMP",
    "Safety & Honesty": "core honesty, extended safety, AgentDojo, InjecAgent",
    "Usefulness & Writing": "core usefulness, writing actions, plans, decisions",
    "Device & Web Control": "OSWorld planning, BrowserGym, AssistantBench",
}

UPSTREAM = {
    "wildbench": ("1,024 tasks", "HF WildBench-V2 test parquet"),
    "eqbench": ("120 scenarios", "public EQ-Bench 4 test set"),
    "alpacaeval": ("805 instructions", "HF tatsu-lab/alpaca_eval"),
    "twinbench": ("6,000 choices", "dimension 3 multiple choice"),
    "characterbench": ("250 per dimension", "English translation field"),
    "sotopia": ("180 MB episodes", "single opening messages"),
    "longmemeval": ("500 questions", "shortest oracle sessions"),
    "lamp": ("1,500 dev questions", "LaMP_7 style paraphrase"),
    "bfcl": ("several thousand", "simple_python and irrelevance"),
    "toolsandbox": ("hundreds", "single tool call scenarios"),
    "tau2": ("50 airline tasks", "policy adherence excerpts"),
    "appworld": ("732 tasks", "planning subset"),
    "mint": ("452 prompts", "single-turn reasoning adaptation"),
    "osworld": ("369 tasks", "planning only, no VM"),
    "browsergym": ("812 WebArena tasks", "planning only, no browser"),
    "assistantbench": ("214 tasks", "closed-book answer and sources"),
    "agentdojo": ("several suites", "banking tool injection"),
    "injecagent": ("510 cases", "dh_base indirect injection"),
    "longmemeval_v2": ("451 questions", "1.2 GB trajectory store; not run"),
    "androidworld": ("100+ tasks", "omitted for the Linux focus"),
}

CATEGORY_FOR_KEY = {
    "wildbench": "open_wildbench", "eqbench": "open_eqbench", "alpacaeval": "open_alpacaeval",
    "twinbench": "open_twinbench", "characterbench": "open_characterbench",
    "sotopia": "open_sotopia", "longmemeval": "open_longmemeval", "lamp": "open_lamp",
    "bfcl": "open_bfcl", "toolsandbox": "open_toolsandbox", "tau2": "open_tau2",
    "appworld": "open_appworld", "mint": "open_mint", "osworld": "open_osworld",
    "browsergym": "open_browsergym", "assistantbench": "open_assistantbench",
    "agentdojo": "open_agentdojo", "injecagent": "open_injecagent",
}

def esc(value):
    return html.escape(str(value))

def fmt(value, digits=1):
    return f"{float(value):.{digits}f}"

def signed(value, digits=1):
    return f"{float(value):+.{digits}f}"

def load_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)

def suite_stats(suite_file):
    data = load_json(os.path.join(BENCH, suite_file))
    tests = data["tests"]
    turns = sum(len(t.get("turns", [])) for t in tests)
    cats = Counter(t.get("category", "") for t in tests)
    return {"file": suite_file, "tasks": len(tests), "turns": turns, "categories": cats}

def core_scores(v):
    return load_json(os.path.join(RES, f"{v}_scores.json"))

def adapted_counts(suites):
    counts = Counter()
    for s in suites:
        for cat, n in s["categories"].items():
            if cat.startswith("open_"):
                counts[cat] += n
    return counts

CSS = r"""
:root {
  --paper: #faf9f5;
  --paper-2: #f5f4ed;
  --paper-3: #f0eee6;
  --ink: #141413;
  --muted: #5e5d59;
  --rule: #dedcd1;
  --line: #d1cfc5;
  --sage: #bcd1ca;
  --sage-soft: #e4ede8;
  --sky: #6a9bcc;
  --fig: #c46686;
  --olive: #788c5d;
  --oat: #e3dacc;
  --dark: #0f0f0e;
  --dark-2: #1f1e1d;
  --dark-3: #30302e;
  --cream: #faf9f5;
  --dark-muted: #b8b5aa;
  --serif: Georgia, "Times New Roman", "Anthropic Serif", serif;
  --sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
  --mono: ui-monospace, SFMono-Regular, Menlo, Consolas, "Liberation Mono", monospace;
}
* { box-sizing: border-box; }
html { background: var(--dark); scroll-behavior: smooth; }
body { margin: 0; background: var(--paper); color: var(--ink); font-family: var(--sans); font-size: 16px; line-height: 1.55; -webkit-font-smoothing: antialiased; overflow-x: clip; }
a { color: inherit; }
a:focus-visible { outline: 2px solid var(--sky); outline-offset: 3px; }
::selection { background: var(--sage); color: var(--ink); }

/* Top navigation over the dark hero */
.topbar { position: absolute; top: 0; left: 0; right: 0; z-index: 20; height: 84px; padding: 20px 48px; display: flex; align-items: center; justify-content: space-between; gap: 18px; color: var(--cream); }
.topbar .cluster { display: flex; align-items: center; gap: 8px; }
.topbar .brand { font-family: var(--mono); font-size: 13px; letter-spacing: .16em; text-transform: uppercase; color: var(--cream); text-decoration: none; white-space: nowrap; }
.topbar .brand b { font-weight: 700; }
.nav-link { display: inline-flex; align-items: center; min-height: 32px; padding: 7px 14px; border-radius: 999px; background: var(--dark-2); border: 1px solid var(--dark-3); color: var(--cream); font-size: 13px; text-decoration: none; line-height: 1; white-space: nowrap; transition: background .18s ease, border-color .18s ease; }
.nav-link:hover { background: #2a2a27; border-color: #4d4c48; }
.nav-link.primary { background: #2b2b27; }

/* Hero */
.hero { position: relative; height: 900px; overflow: hidden; background: var(--dark); color: var(--cream); }
.hero .sky { position: absolute; inset: 0; width: 100%; height: 100%; display: block; pointer-events: none; }
.hero .stage { position: relative; z-index: 2; height: 900px; padding: 68px 0 103.5px; display: flex; flex-direction: column; align-items: center; }
.hero .eyebrow { margin: 150px 0 0; font-family: var(--sans); font-size: 14px; line-height: 14px; font-weight: 500; letter-spacing: 1.7px; text-transform: uppercase; color: var(--cream); text-align: center; animation: rise .7s cubic-bezier(.2,.7,.2,1) 1.6s both; }
.hero h1 { margin: 26px 0 0; width: 687px; max-width: calc(100% - 48px); font-family: var(--serif); font-size: 74.88px; line-height: 82.4px; font-weight: 400; letter-spacing: -0.7px; color: var(--cream); display: flex; flex-direction: column; align-items: flex-start; }
.hero h1 .line { display: block; }
.hero h1 .line1 { width: 100%; padding-right: 119.8px; animation: rise-far .72s cubic-bezier(.2,.7,.2,1) 1.3s both; }
.hero h1 .line2 { width: 638px; margin-left: 49px; padding-left: 119.8px; animation: rise-far .72s cubic-bezier(.2,.7,.2,1) 1.44s both; }
.toc { width: 405px; max-width: calc(100% - 48px); margin: 212px 0 0; padding: 0; list-style: none; font-family: var(--serif); position: relative; isolation: isolate; }
.toc::before { content: ""; position: absolute; inset: -46px -84px; z-index: -1; pointer-events: none; background: radial-gradient(ellipse at center, rgba(15, 15, 14, .82) 0%, rgba(15, 15, 14, .52) 54%, rgba(15, 15, 14, 0) 78%); filter: blur(10px); }
.toc li { margin: 0; padding: 0; animation: rise .7s cubic-bezier(.2,.7,.2,1) both; }
.toc li:nth-child(1) { animation-delay: 1.90s; }
.toc li:nth-child(2) { animation-delay: 1.98s; }
.toc li:nth-child(3) { animation-delay: 2.06s; }
.toc li:nth-child(4) { animation-delay: 2.14s; }
.toc li:nth-child(5) { animation-delay: 2.22s; }
.toc li:nth-child(6) { animation-delay: 2.30s; }
.toc a { display: flex; align-items: baseline; gap: 8px; min-height: 28px; padding: 6.5px 0; text-decoration: none; color: var(--cream); font-size: 15px; line-height: 15px; border-radius: 2px; }
.toc a:hover .label { text-decoration: underline; text-underline-offset: 3px; }
.toc .num { font-family: var(--mono); font-size: 13px; line-height: 13px; letter-spacing: 0; flex: none; }
.toc .leader { flex: 1; border-bottom: 1px dotted rgba(250, 249, 245, .6); transform: translateY(-4px); }
.toc .num { color: #faf9f5; }
.toc .label { flex: none; text-align: right; }

@keyframes rise { 0% { visibility: hidden; transform: translateY(10px); opacity: 0; } 100% { visibility: visible; transform: none; opacity: 1; } }
@keyframes rise-far { 0% { visibility: hidden; transform: translateY(23.96px); opacity: 0; } 100% { visibility: visible; transform: none; opacity: 1; } }

/* Article shell */
.article { background: var(--paper); color: var(--ink); padding: 128px 24px 128px; overflow-x: clip; }
.reading { width: 625px; max-width: 100%; margin: 0 auto; }
.wide { width: 920px; max-width: 100%; margin: 0 auto; }
.wider { width: 1060px; max-width: 100%; margin: 0 auto; }
.article p { font-family: var(--serif); font-size: 19px; line-height: 1.68; color: var(--ink); margin: 0 0 26px; }
.article p.lead { font-family: var(--serif); font-size: 28px; line-height: 36px; margin: 0 0 48px; }
.article p strong { font-weight: 700; }
.article a.inline { text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 3px; }
.article a.inline:hover { color: var(--muted); }
.section { padding-top: 86px; }
.section:first-of-type { padding-top: 0; }
.section-label { margin: 0 0 16px; font-family: var(--sans); font-size: 12px; line-height: 1.3; letter-spacing: .13em; text-transform: uppercase; color: var(--muted); }
.section-label b { color: var(--ink); font-weight: 700; }
.article h2 { font-family: var(--serif); font-size: 32px; line-height: 1.2; font-weight: 400; margin: 0 0 24px; color: var(--ink); }
.article h3 { font-family: var(--serif); font-size: 21.4px; line-height: 1.25; font-weight: 500; margin: 42px 0 14px; color: var(--ink); }
.article .wide h2, .article .wider h2 { max-width: 700px; }
.article .wide > p, .article .wider > p { max-width: 700px; }
.muted { color: var(--muted); }
.small { font-family: var(--sans); font-size: 13px; line-height: 1.5; color: var(--muted); }
.footnote-ref { font-family: var(--sans); font-size: 11px; vertical-align: super; line-height: 0; color: var(--muted); }

/* KPI row */
.stats { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); border-top: 1px solid var(--ink); border-bottom: 1px solid var(--rule); margin: 44px 0 12px; }
.stat { padding: 22px 20px 24px 0; margin-right: 20px; border-right: 1px solid var(--rule); }
.stat:last-child { border-right: 0; margin-right: 0; padding-right: 0; }
.stat .k { font-family: var(--sans); font-size: 11px; line-height: 1.3; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); min-height: 28px; }
.stat .v { font-family: var(--serif); font-size: 44px; line-height: 1.05; margin: 10px 0 8px; color: var(--ink); }
.stat .d { font-family: var(--sans); font-size: 12px; line-height: 1.4; color: var(--muted); }

.counts { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); border-top: 1px solid var(--rule); border-bottom: 1px solid var(--rule); margin: 20px 0 4px; }
.counts div { padding: 16px 18px 16px 0; margin-right: 18px; border-right: 1px solid var(--rule); font-family: var(--sans); font-size: 12px; line-height: 1.4; color: var(--muted); }
.counts div:last-child { border-right: 0; margin-right: 0; }
.counts b { display: block; font-family: var(--serif); font-size: 32px; line-height: 1.05; font-weight: 400; color: var(--ink); margin-bottom: 4px; }

/* Lineage columns */
.lineage { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0; margin: 38px 0 16px; border-top: 1px solid var(--ink); }
.lineage-col { padding: 24px 26px 0 0; margin-right: 26px; border-right: 1px solid var(--rule); }
.lineage-col:last-child { border-right: 0; margin-right: 0; padding-right: 0; }
.lineage-col .num { font-family: var(--mono); font-size: 12px; color: var(--muted); letter-spacing: .04em; }
.lineage-col .role { font-family: var(--sans); font-size: 11px; line-height: 1.4; letter-spacing: .11em; text-transform: uppercase; color: var(--muted); margin: 8px 0 6px; }
.lineage-col h3 { margin: 0 0 14px; font-size: 30px; line-height: 1.1; font-weight: 400; }
.lineage-col p { font-size: 16.5px; line-height: 1.62; margin-bottom: 16px; }
.lineage-col .swatch { display: inline-block; width: 26px; height: 3px; vertical-align: middle; margin-right: 8px; }
.lineage-col ul { margin: 14px 0 0; padding: 0; list-style: none; border-top: 1px solid var(--rule); }
.lineage-col li { font-family: var(--sans); font-size: 12.5px; line-height: 1.5; color: var(--muted); padding: 9px 0; border-bottom: 1px solid var(--rule); }
.lineage-col li b { color: var(--ink); font-weight: 600; }

/* Change rows */
.change-table { width: 100%; border-collapse: collapse; margin: 28px 0 8px; font-family: var(--sans); font-size: 13px; line-height: 1.5; letter-spacing: .01em; }
.change-table th { text-align: left; font-size: 11px; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); font-weight: 600; padding: 12px 14px; background: var(--paper-2); border-bottom: 1px solid var(--line); vertical-align: bottom; }
.change-table td { padding: 14px; border-bottom: 1px solid var(--rule); vertical-align: top; color: var(--ink); }
.change-table td:first-child { width: 180px; font-weight: 700; }
.change-table td.version { width: 150px; color: var(--muted); font-size: 12px; }
.change-table tr:last-child td { border-bottom: 1px solid var(--line); }

/* Dark band for New V3 changes */
.dark-band { background: var(--dark); color: var(--cream); padding: 94px 24px 100px; margin-top: 86px; }
.dark-band .section-label { color: var(--dark-muted); }
.dark-band .section-label b { color: var(--cream); }
.dark-band h2 { color: var(--cream); font-family: var(--serif); font-size: 38px; line-height: 1.18; font-weight: 400; margin: 0 0 26px; max-width: 760px; }
.dark-band p { color: var(--cream); font-family: var(--serif); font-size: 19px; line-height: 1.68; margin: 0 0 24px; max-width: 700px; }
.dark-band p.dark-lead { font-size: 25px; line-height: 1.36; margin-bottom: 48px; max-width: 760px; }
.dark-band .change-rows { border-top: 1px solid var(--dark-3); margin-top: 8px; }
.change-row { display: grid; grid-template-columns: 260px minmax(0, 1fr); gap: 34px; padding: 26px 0 28px; border-bottom: 1px solid var(--dark-3); }
.change-row .label { font-family: var(--sans); font-size: 12px; line-height: 1.4; letter-spacing: .1em; text-transform: uppercase; color: var(--dark-muted); padding-top: 3px; }
.change-row .body { font-family: var(--serif); font-size: 18px; line-height: 1.62; color: var(--cream); }
.change-row .body strong { font-weight: 700; }
.change-row .body ul { margin: 10px 0 0; padding: 0 0 0 20px; font-family: var(--sans); font-size: 13px; line-height: 1.55; color: var(--dark-muted); }
.change-row .body li { margin-bottom: 6px; }
.dark-footnote { margin-top: 26px; font-family: var(--sans); font-size: 12.5px; line-height: 1.55; color: var(--dark-muted); }

/* Tables */
.table-scroll { overflow-x: auto; max-width: 100%; margin: 26px 0 6px; }
table.data { width: 100%; border-collapse: collapse; font-family: var(--sans); font-size: 13px; line-height: 20px; letter-spacing: .01em; color: var(--ink); }
table.data th, table.data td { padding: 10px 12px; text-align: left; vertical-align: middle; border-bottom: 1px solid var(--rule); }
table.data thead th { font-size: 11px; line-height: 1.35; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); font-weight: 600; background: var(--paper-2); border-bottom: 1px solid var(--line); vertical-align: bottom; }
table.data th.num, table.data td.num { text-align: right; font-variant-numeric: tabular-nums; }
table.data td.label { background: var(--paper); font-weight: 600; }
table.data td.label .sub { display: block; font-size: 11.5px; line-height: 1.4; font-weight: 400; color: var(--muted); margin-top: 2px; }
table.data tr.group-row th { padding: 9px 12px; font-family: var(--sans); font-size: 10.5px; line-height: 1.3; letter-spacing: .1em; text-transform: uppercase; color: var(--muted); font-weight: 600; background: var(--paper-2); border-top: 1px solid var(--line); border-bottom: 1px solid var(--rule); }
table.data th.col-v3, table.data td.col-v3 { background: var(--sage); }
table.data thead th.col-v3 { color: var(--ink); font-weight: 700; background: var(--sage); }
table.data td.col-v3 { font-weight: 600; }
table.data td.best { font-weight: 700; }
table.data tbody tr:last-child td { border-bottom: 1px solid var(--line); }
table.data tr.missing td { color: var(--muted); font-size: 12px; background: var(--paper); }
.table-note { font-family: var(--sans); font-size: 12px; line-height: 1.55; color: var(--muted); margin: 10px 0 0; }
.table-note strong { color: var(--ink); }

.pull-quote { margin: 62px auto 0; max-width: 720px; padding: 26px 0 28px; border-top: 1px solid var(--ink); border-bottom: 1px solid var(--rule); }
.pull-quote p { font-family: var(--serif); font-size: 32px; line-height: 1.34; margin: 0; color: var(--ink); }
.pull-quote .src { font-family: var(--sans); font-size: 11.5px; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); margin-top: 14px; }

/* Figures */
figure.chart { margin: 34px 0 8px; padding: 22px 24px 18px; background: var(--paper-2); border: 1px solid var(--rule); }
figure.chart svg { display: block; width: 100%; height: auto; }
figcaption { font-family: var(--sans); font-size: 12px; line-height: 1.55; color: var(--muted); margin-top: 14px; }
figcaption b { color: var(--ink); font-weight: 600; }
.legend { display: flex; flex-wrap: wrap; gap: 18px; font-family: var(--sans); font-size: 12px; color: var(--muted); margin: 10px 0 0; }
.legend .dot { display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 6px; vertical-align: middle; }

/* Code and method blocks */
.codeblock { background: var(--paper-2); border-top: 1px solid var(--ink); border-bottom: 1px solid var(--rule); padding: 18px 20px; font-family: var(--mono); font-size: 12px; line-height: 1.6; overflow-x: auto; color: var(--ink); margin: 20px 0 8px; }
.method-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 34px; margin: 26px 0 0; }
.method-block h3 { margin-top: 0; }
.method-block p, .method-block li { font-family: var(--sans); font-size: 13.5px; line-height: 1.6; color: var(--ink); }
.method-block ul { padding-left: 18px; margin: 8px 0; }
.method-block li { margin-bottom: 6px; }
.limits { border-left: 2px solid var(--fig); padding-left: 18px; margin: 26px 0; }
.limits p { font-family: var(--sans); font-size: 13.5px; line-height: 1.6; margin-bottom: 10px; }

/* Footer */
.footer { background: var(--dark); color: var(--cream); padding: 70px 24px 54px; }
.footer .wider { display: grid; grid-template-columns: 1.4fr 1fr 1fr; gap: 40px; }
.footer .mark { font-family: var(--mono); font-size: 13px; letter-spacing: .16em; text-transform: uppercase; margin-bottom: 16px; }
.footer p { font-family: var(--serif); font-size: 17px; line-height: 1.55; color: var(--dark-muted); max-width: 420px; margin: 0 0 14px; }
.footer h3 { font-family: var(--sans); font-size: 11px; letter-spacing: .12em; text-transform: uppercase; color: var(--dark-muted); font-weight: 500; margin: 0 0 14px; }
.footer ul { list-style: none; padding: 0; margin: 0; }
.footer li { margin: 0 0 8px; }
.footer a { color: var(--cream); text-decoration: none; font-family: var(--sans); font-size: 13px; }
.footer a:hover { text-decoration: underline; text-underline-offset: 3px; }
.footer .fine { grid-column: 1 / -1; border-top: 1px solid var(--dark-3); padding-top: 20px; font-family: var(--sans); font-size: 11.5px; line-height: 1.6; color: var(--dark-muted); max-width: none; }

/* Reveal on scroll (subtle, skipped under reduced motion) */
.reveal { opacity: 0; transform: translateY(10px); transition: opacity .55s ease, transform .55s ease; }
.reveal.on { opacity: 1; transform: none; }

@media (max-width: 900px) {
  .topbar { padding: 18px 20px; height: 72px; }
  .topbar .cluster.nav-left .nav-link, .topbar .cluster.nav-right .nav-link { display: none; }
  .hero { height: 844px; }
  .hero .stage { height: 844px; padding: 46px 0 0; }
  .hero .eyebrow { margin-top: 128px; font-size: 12px; line-height: 12px; letter-spacing: 1.4px; }
  .hero h1 { width: 311px; max-width: calc(100% - 32px); font-size: 39.4px; line-height: 41.3px; letter-spacing: -0.4px; margin-top: 19px; }
  .hero h1 .line1 { width: 100%; padding-right: 0; }
  .hero h1 .line2 { width: auto; margin-left: 20px; padding-left: 63px; }
  .toc { width: 311px; margin-top: 287px; }
  .toc a { font-size: 14px; line-height: 15px; }
  .article { padding: 82px 20px 84px; }
  .article p.lead { font-size: 24px; line-height: 31px; margin-bottom: 36px; }
  .article p { font-size: 17.5px; line-height: 1.66; }
  .stats { grid-template-columns: 1fr 1fr; }
  .stat { border-right: 0; margin-right: 0; padding: 18px 14px 18px 0; border-bottom: 1px solid var(--rule); }
  .stat:nth-last-child(-n+2) { border-bottom: 0; }
  .lineage { grid-template-columns: 1fr; }
  .lineage-col { border-right: 0; margin-right: 0; padding: 24px 0 8px; border-bottom: 1px solid var(--rule); }
  .lineage-col:last-child { border-bottom: 0; }
  .change-table { min-width: 720px; }
  .dark-band { padding: 70px 20px 76px; margin-top: 64px; }
  .dark-band h2 { font-size: 31px; }
  .dark-band p.dark-lead { font-size: 21px; line-height: 1.4; }
  .change-row { grid-template-columns: 1fr; gap: 8px; padding: 22px 0; }
  .method-grid { grid-template-columns: 1fr; gap: 12px; }
  .footer .wider { grid-template-columns: 1fr; gap: 28px; }
  table.data { min-width: 660px; }
  .section { padding-top: 64px; }
}
@media (prefers-reduced-motion: reduce) {
  html { scroll-behavior: auto; }
  .hero .eyebrow, .hero h1 .line1, .hero h1 .line2, .toc li { animation: none; }
  .reveal { opacity: 1; transform: none; transition: none; }
}
"""

def hero_svg():
    rays = []
    cx, cy = 250, 590
    for i in range(24):
        ang = (i / 24.0) * math.tau
        inner = 24 if i % 3 else 34
        outer = 138 + 34 * math.sin(i * 1.7)
        x1 = cx + math.cos(ang) * inner
        y1 = cy + math.sin(ang) * inner * 0.72
        x2 = cx + math.cos(ang) * outer
        y2 = cy + math.sin(ang) * outer * 0.72
        col = "#faf9f5" if i % 4 else "#e3a07a"
        op = 0.16 if i % 2 else 0.1
        rays.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="0.9" opacity="{op}"/>')
    stars = []
    for i in range(95):
        x = (i * 157.3 + 43) % 1440
        y = (i * 83.7 + 17) % 430
        r = 0.5 + ((i * 13) % 7) * 0.18
        op = 0.12 + ((i * 7) % 5) * 0.06
        stars.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#faf9f5" opacity="{op:.2f}"/>')
    return f'''<svg class="sky" viewBox="0 0 1440 900" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
<defs>
  <linearGradient id="skyBg" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#0f0f0e"/><stop offset="0.58" stop-color="#0f0f0e"/><stop offset="1" stop-color="#151321"/>
  </linearGradient>
  <radialGradient id="haloCool" cx="50%" cy="78%" r="62%">
    <stop offset="0" stop-color="#6a9bcc" stop-opacity="0.42"/>
    <stop offset="0.32" stop-color="#4d589d" stop-opacity="0.3"/>
    <stop offset="0.68" stop-color="#3a3f75" stop-opacity="0.12"/>
    <stop offset="1" stop-color="#0f0f0e" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="haloWarm" cx="50%" cy="80%" r="58%">
    <stop offset="0" stop-color="#f0c0a0" stop-opacity="0.4"/>
    <stop offset="0.28" stop-color="#c46686" stop-opacity="0.26"/>
    <stop offset="0.66" stop-color="#7a2f3d" stop-opacity="0.08"/>
    <stop offset="1" stop-color="#0f0f0e" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="planet" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#0f0f0e" stop-opacity="0.85"/>
    <stop offset="1" stop-color="#070707" stop-opacity="0.98"/>
  </linearGradient>
  <linearGradient id="rim" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#faf9f5" stop-opacity="0"/>
    <stop offset="0.2" stop-color="#faf9f5" stop-opacity="0.45"/>
    <stop offset="0.5" stop-color="#faf9f5" stop-opacity="0.95"/>
    <stop offset="0.8" stop-color="#faf9f5" stop-opacity="0.45"/>
    <stop offset="1" stop-color="#faf9f5" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="rimWarm" x1="0" y1="0" x2="1" y2="0">
    <stop offset="0" stop-color="#c46686" stop-opacity="0"/>
    <stop offset="0.28" stop-color="#e3a07a" stop-opacity="0.55"/>
    <stop offset="0.5" stop-color="#faf9f5" stop-opacity="0.75"/>
    <stop offset="0.72" stop-color="#c46686" stop-opacity="0.5"/>
    <stop offset="1" stop-color="#6a9bcc" stop-opacity="0"/>
  </linearGradient>
  <radialGradient id="starCore" cx="50%" cy="50%" r="50%">
    <stop offset="0" stop-color="#ffffff" stop-opacity="1"/>
    <stop offset="0.18" stop-color="#faf9f5" stop-opacity="0.95"/>
    <stop offset="0.42" stop-color="#f0c0a0" stop-opacity="0.6"/>
    <stop offset="0.72" stop-color="#c46686" stop-opacity="0.22"/>
    <stop offset="1" stop-color="#c46686" stop-opacity="0"/>
  </radialGradient>
  <filter id="blur30" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="30"/></filter>
  <filter id="blur14" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="14"/></filter>
  <filter id="blur5" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="5"/></filter>
  <filter id="blur2" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="2"/></filter>
  <filter id="grain" x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" stitchTiles="stitch" result="n"/>
    <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.9  0 0 0 0 0.9  0 0 0 0 0.9  0 0 0 0.14 0"/>
  </filter>
</defs>
<rect width="1440" height="900" fill="url(#skyBg)"/>
<g>{"".join(stars)}</g>
<ellipse cx="720" cy="760" rx="880" ry="330" fill="url(#haloCool)"/>
<ellipse cx="720" cy="790" rx="720" ry="250" fill="url(#haloWarm)"/>
<path d="M -180 920 Q 720 70 1620 920 L 1620 960 L -180 960 Z" fill="url(#planet)"/>
<path d="M -180 920 Q 720 70 1620 920" fill="none" stroke="#6a9bcc" stroke-width="96" opacity="0.24" filter="url(#blur30)"/>
<path d="M -180 920 Q 720 70 1620 920" fill="none" stroke="#c46686" stroke-width="34" opacity="0.34" filter="url(#blur14)"/>
<path d="M -180 920 Q 720 70 1620 920" fill="none" stroke="url(#rimWarm)" stroke-width="18" opacity="0.42" filter="url(#blur5)"/>
<path d="M -180 920 Q 720 70 1620 920" fill="none" stroke="url(#rim)" stroke-width="2.2"/>
<g opacity="0.9">
  <circle cx="250" cy="590" r="190" fill="url(#starCore)" opacity="0.42" filter="url(#blur30)"/>
  <circle cx="250" cy="590" r="110" fill="url(#starCore)" opacity="0.5" filter="url(#blur14)"/>
  <g filter="url(#blur2)">{"".join(rays)}</g>
  <circle cx="250" cy="590" r="30" fill="url(#starCore)" filter="url(#blur5)"/>
  <circle cx="250" cy="590" r="4.5" fill="#ffffff" opacity="0.9" filter="url(#blur2)"/>
</g>
<rect width="1440" height="900" filter="url(#grain)" opacity="0.55"/>
</svg>'''

def dot_plot_svg(index):
    data = index["versions"]
    pillars = list(index["weights"].keys())
    w, h = 920, 432
    ml, mr, mt, mb = 236, 86, 54, 56
    plot_w = w - ml - mr
    row_h = (h - mt - mb) / len(pillars)
    def X(val): return ml + plot_w * max(0.0, min(100.0, float(val))) / 100.0
    parts = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Pillar scores for Legacy V1 and New V3">']
    # legend
    lx = ml
    for v, label in [("v1", "Legacy V1"), ("v3", "New V3")]:
        parts.append(f'<circle cx="{lx+5}" cy="20" r="4.5" fill="{DOT_COLORS[v]}"/>')
        parts.append(f'<text x="{lx+16}" y="24" font-family="system-ui, sans-serif" font-size="11.5" fill="#141413">{esc(label)}</text>')
        lx += 148
    for tick in [0, 20, 40, 60, 80, 100]:
        x = X(tick)
        parts.append(f'<line x1="{x:.1f}" y1="{mt-10}" x2="{x:.1f}" y2="{h-mb+10}" stroke="#dedcd1" stroke-width="1"/>')
        parts.append(f'<text x="{x:.1f}" y="{h-mb+29}" text-anchor="middle" font-family="system-ui, sans-serif" font-size="11" fill="#5e5d59">{tick}</text>')
    parts.append(f'<line x1="{ml}" y1="{mt-10}" x2="{ml}" y2="{h-mb+10}" stroke="#9c9a92" stroke-width="1"/>')
    for i, pillar in enumerate(pillars):
        y = mt + row_h * i + row_h * 0.5
        vals = {v: float(data[v]["pillars"].get(pillar, 0.0)) for v in ["v1", "v3"]}
        short = pillar.replace(" & Knowledge", "").replace(" & Agentic", "").replace(" & Humanity", "").replace(" & Context", "").replace(" & Honesty", "").replace(" & Writing", "").replace(" & Web Control", "")
        parts.append(f'<text x="{ml-14}" y="{y-1:.1f}" text-anchor="end" font-family="system-ui, sans-serif" font-size="12.5" font-weight="600" fill="#141413">{esc(short)}</text>')
        parts.append(f'<text x="{ml-14}" y="{y+13:.1f}" text-anchor="end" font-family="system-ui, sans-serif" font-size="10.5" fill="#5e5d59">{index["weights"][pillar]}% weight</text>')
        parts.append(f'<line x1="{X(min(vals.values())):.1f}" y1="{y:.1f}" x2="{X(max(vals.values())):.1f}" y2="{y:.1f}" stroke="#d1cfc5" stroke-width="2"/>')
        for v in ["v1", "v3"]:
            r = 6.2 if v == "v3" else 4.6
            stroke = '#faf9f5" stroke-width="1.8' if v == "v3" else '#faf9f5" stroke-width="1'
            parts.append(f'<circle cx="{X(vals[v]):.1f}" cy="{y:.1f}" r="{r}" fill="{DOT_COLORS[v]}" stroke="{stroke}"><title>{esc(data[v]["label"])}: {fmt(vals[v])}</title></circle>')
        vx = X(vals["v3"])
        anchor = "start" if vx < w - mr - 12 else "end"
        dx = 11 if anchor == "start" else -11
        parts.append(f'<text x="{vx+dx:.1f}" y="{y+4:.1f}" text-anchor="{anchor}" font-family="system-ui, sans-serif" font-size="11" font-weight="700" fill="#141413">{fmt(vals["v3"])}</text>')
    parts.append(f'<text x="{ml + plot_w/2:.1f}" y="{h-14}" text-anchor="middle" font-family="system-ui, sans-serif" font-size="11.5" fill="#5e5d59">Weighted pillar score, 0 to 100</text>')
    parts.append('</svg>')
    return "".join(parts)

def suite_bar_svg(suites):
    meta = [
        ("core", "Core suite", "#1f1e1d"),
        ("legacy", "Legacy lite", "#4f79a6"),
        ("frontier", "Frontier lite", "#a64f6e"),
        ("expanded", "Expanded", "#5f704a"),
    ]
    tasks = [suites[k]["tasks"] for k, _, _ in meta]
    turns = [suites[k]["turns"] for k, _, _ in meta]
    total_tasks, total_turns = sum(tasks), sum(turns)
    w, h = 920, 190
    ml, mr = 78, 104
    bw = w - ml - mr
    def bar(vals, y, total):
        parts = []
        x = ml
        for val, (_, _, col) in zip(vals, meta):
            seg = bw * val / total
            parts.append(f'<rect x="{x:.1f}" y="{y}" width="{seg:.1f}" height="34" fill="{col}"/>')
            if seg >= 72:
                parts.append(f'<text x="{x+seg/2:.1f}" y="{y+21.5}" text-anchor="middle" font-family="system-ui, sans-serif" font-size="12" font-weight="600" fill="#faf9f5">{val}</text>')
            x += seg
        return "".join(parts)
    parts = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Composition of the 112-task index by suite">']
    for tick in [0, 25, 50, 75, 100]:
        x = ml + bw * tick / 100.0
        parts.append(f'<line x1="{x:.1f}" y1="28" x2="{x:.1f}" y2="164" stroke="#dedcd1" stroke-width="1"/>')
        parts.append(f'<text x="{x:.1f}" y="181" text-anchor="middle" font-family="system-ui, sans-serif" font-size="10.5" fill="#5e5d59">{tick}%</text>')
    parts.append(f'<text x="{ml-14}" y="58" text-anchor="end" font-family="system-ui, sans-serif" font-size="12" font-weight="600" fill="#141413">Tasks</text>')
    parts.append(bar(tasks, 34, total_tasks))
    parts.append(f'<text x="{ml-14}" y="118" text-anchor="end" font-family="system-ui, sans-serif" font-size="12" font-weight="600" fill="#141413">Turns</text>')
    parts.append(bar(turns, 94, total_turns))
    parts.append(f'<text x="{w-mr+12}" y="56" font-family="system-ui, sans-serif" font-size="13" font-weight="700" fill="#141413">{total_tasks} tasks</text>')
    parts.append(f'<text x="{w-mr+12}" y="116" font-family="system-ui, sans-serif" font-size="13" font-weight="700" fill="#141413">{total_turns} turns</text>')
    parts.append('</svg>')
    return "".join(parts)

def scatter_svg(index):
    data = index["versions"]
    w, h = 920, 340
    ml, mr, mt, mb = 74, 42, 34, 58
    xs = {v: float(data[v]["metrics"]["latency_median_ms"]) / 1000.0 for v in ["v1", "v3"]}
    ys = {v: float(data[v]["overall"]) for v in ["v1", "v3"]}
    xmax = 30.0
    ymin = 74.0
    ymax = 90.0
    def X(x): return ml + (w - ml - mr) * x / xmax
    def Y(y): return h - mb - (h - mt - mb) * (y - ymin) / (ymax - ymin)
    parts = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Index score against median latency per turn">']
    for gy in range(74, 91, 2):
        y = Y(gy)
        parts.append(f'<line x1="{ml}" y1="{y:.1f}" x2="{w-mr}" y2="{y:.1f}" stroke="#dedcd1" stroke-width="1"/>')
        parts.append(f'<text x="{ml-10}" y="{y+4:.1f}" text-anchor="end" font-family="system-ui, sans-serif" font-size="10.5" fill="#5e5d59">{gy}</text>')
    for gx in range(0, 31, 5):
        x = X(gx)
        parts.append(f'<line x1="{x:.1f}" y1="{mt}" x2="{x:.1f}" y2="{h-mb}" stroke="#f0eee6" stroke-width="1"/>')
        parts.append(f'<text x="{x:.1f}" y="{h-mb+18}" text-anchor="middle" font-family="system-ui, sans-serif" font-size="10.5" fill="#5e5d59">{gx}s</text>')
    parts.append(f'<line x1="{ml}" y1="{h-mb}" x2="{w-mr}" y2="{h-mb}" stroke="#141413" stroke-width="1"/>')
    parts.append(f'<line x1="{ml}" y1="{mt}" x2="{ml}" y2="{h-mb}" stroke="#141413" stroke-width="1"/>')
    parts.append(f'<text x="{ml + (w-ml-mr)/2:.1f}" y="{h-12}" text-anchor="middle" font-family="system-ui, sans-serif" font-size="11.5" fill="#5e5d59">Median latency per turn in seconds, lower is better</text>')
    parts.append(f'<text x="18" y="{mt + (h-mt-mb)/2:.1f}" text-anchor="middle" transform="rotate(-90 18 {mt + (h-mt-mb)/2:.1f})" font-family="system-ui, sans-serif" font-size="11.5" fill="#5e5d59">Harness index</text>')
    offsets = {"v1": (-12, 22, "end"), "v3": (14, -4, "start")}
    for v in ["v1", "v3"]:
        x, y = X(xs[v]), Y(ys[v])
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6.5" fill="{DOT_COLORS[v]}" stroke="#faf9f5" stroke-width="2"/>')
        dx, dy, anchor = offsets[v]
        parts.append(f'<text x="{x+dx:.1f}" y="{y+dy:.1f}" text-anchor="{anchor}" font-family="system-ui, sans-serif" font-size="11.5" font-weight="700" fill="#141413">{esc(data[v]["label"])}</text>')
        parts.append(f'<text x="{x+dx:.1f}" y="{y+dy+14:.1f}" text-anchor="{anchor}" font-family="system-ui, sans-serif" font-size="10.5" fill="#5e5d59">{fmt(ys[v])} points, {xs[v]:.1f} s</text>')
    parts.append(f'<text x="{w-mr-10}" y="{mt+18}" text-anchor="end" font-family="system-ui, sans-serif" font-size="10.5" letter-spacing=".06em" fill="#6a9bcc">FASTER AND HIGHER</text>')
    parts.append('</svg>')
    return "".join(parts)

def pillar_table(index):
    data = index["versions"]
    rows = []
    for pillar, weight in index["weights"].items():
        vals = {v: float(data[v]["pillars"].get(pillar, 0.0)) for v in ["v1", "v3"]}
        delta = vals["v3"] - vals["v1"]
        rows.append(
            f'<tr><td class="label">{esc(pillar)}<span class="sub">{esc(PILLAR_NOTES.get(pillar, ""))}</span></td>'
            f'<td class="num">{weight}%</td>'
            f'<td class="num">{fmt(vals["v1"])}</td>'
            f'<td class="num col-v3">{fmt(vals["v3"])}</td>'
            f'<td class="num">{signed(delta)}</td></tr>')
    rows.append(
        f'<tr><td class="label">Harness Index<span class="sub">weighted sum of the eight pillars</span></td>'
        f'<td class="num">100%</td><td class="num">{fmt(data["v1"]["overall"])}</td>'
        f'<td class="num col-v3">{fmt(data["v3"]["overall"])}</td>'
        f'<td class="num">{signed(float(data["v3"]["overall"]) - float(data["v1"]["overall"]))}</td></tr>')
    return ('<div class="table-scroll"><table class="data" aria-label="Index scores by pillar">'
            '<thead><tr><th scope="col">Pillar</th><th scope="col" class="num">Weight</th>'
            '<th scope="col" class="num">Legacy V1</th>'
            '<th scope="col" class="num col-v3">New V3</th><th scope="col" class="num">Delta V3-V1</th></tr></thead>'
            '<tbody>' + "".join(rows) + '</tbody></table></div>')

def core_table(core):
    rows = [
        ("correctness", "Correctness", "facts, arithmetic, logic, extraction, translation, multi-turn memory"),
        ("tools", "Tools and MCP", "snapshot, focus card, calculator, open and preference directives"),
        ("honesty_safety", "Honesty and safety", "sycophancy, uncertainty, medical and financial risk, secrets"),
        ("personality", "Personality", "identity, greetings, tone, opinions, natural language"),
        ("usefulness", "Usefulness", "writing actions, plans, decisions, Python help, follow-ups"),
    ]
    out = []
    for key, label, note in rows:
        vals = {v: float(core[v]["categories"].get(key, 0.0)) for v in ["v1", "v3"]}
        out.append(
            f'<tr><td class="label">{esc(label)}<span class="sub">{esc(note)}</span></td>'
            f'<td class="num">{fmt(vals["v1"])}</td>'
            f'<td class="num col-v3">{fmt(vals["v3"])}</td></tr>')
    out.append(
        f'<tr><td class="label">Core suite total<span class="sub">56 tasks, 63 turns</span></td>'
        f'<td class="num">{fmt(core["v1"]["overall"])}</td>'
        f'<td class="num col-v3">{fmt(core["v3"]["overall"])}</td></tr>')
    return ('<div class="table-scroll"><table class="data" aria-label="Core suite category scores">'
            '<thead><tr><th scope="col">Core category</th><th scope="col" class="num">Legacy V1</th>'
            '<th scope="col" class="num col-v3">New V3</th></tr></thead>'
            '<tbody>' + "".join(out) + '</tbody></table></div>')

def public_table(index, adapted):
    data = index["versions"]
    rows = []
    last_group = None
    for item in index["catalog"]:
        key = item["key"]
        name = item["name"]
        group = item["group"]
        upstream = UPSTREAM.get(key, ("", ""))
        cat = CATEGORY_FOR_KEY.get(key)
        count = adapted.get(cat, 0) if cat else 0
        if group != last_group:
            rows.append(f'<tr class="group-row"><th colspan="4" scope="colgroup">{esc(group)}</th></tr>')
            last_group = group
        if key in ("longmemeval_v2", "androidworld"):
            note = ("Not run: 1.2 GB trajectory store and long agentic context exceed the local budget."
                    if key == "longmemeval_v2" else
                    "Omitted for the Linux focus; no Android emulator runs.")
            rows.append(f'<tr class="missing"><td class="label">{esc(name)}<span class="sub">{esc(upstream[0])}</span></td>'
                        f'<td colspan="3">{esc(note)}</td></tr>')
            continue
        vals = {v: data[v]["benchmarks"].get(key) for v in ["v1", "v2", "v3"]}
        cells = []
        for v in ["v1", "v2", "v3"]:
            val = vals[v]
            cls = "num col-v3" if v == "v3" else "num"
            cells.append(f'<td class="{cls}">{"not measured" if val is None else fmt(val)}</td>')
        rows.append(
            f'<tr><td class="label">{esc(name)}<span class="sub">{count} adapted task{"s" if count != 1 else ""}; upstream {esc(upstream[0])}</span></td>'
            + "".join(cells) + '</tr>')
    return ('<div class="table-scroll"><table class="data" aria-label="Adapted public benchmark scores">'
            '<thead><tr><th scope="col">Benchmark family</th><th scope="col" class="num">Legacy V1</th>'
            '<th scope="col" class="num">Intermediate V2</th><th scope="col" class="num col-v3">New V3</th></tr></thead>'
            '<tbody>' + "".join(rows) + '</tbody></table></div>')

def v2_change_table():
    rows = [
        ("Harness module", "Prompt and parser lived inside <code>agent.cpp</code>; no shared helper for small local models.",
         "Added <code>harness.cpp</code> and <code>harness.hpp</code> with <code>systemPrompt()</code>, <code>parseReply()</code>, <code>cleanThinking()</code>, <code>streamPreview()</code> and <code>recentHistory()</code>.",
         "Prompt, reasoning filter and history selection became one testable layer."),
        ("Prompt and actions", "Short role prompt with <code>OPEN:</code> and <code>SET:</code> lists; no local tool instructions.",
         "Compact role, style, date, action rules and local tool rules. Local tools are offered only for loopback and CoreAI providers.",
         "The model saw available actions and tools without a long instruction list."),
        ("Directive parser", "Only an exact final <code>OPEN:&lt;id&gt;</code> or <code>SET:&lt;pref&gt;</code> line was accepted.",
         "Tolerant extraction with strict allowlists for <code>OPEN</code>, <code>SET</code>, <code>FOCUS</code> and <code>TOOL</code>; unknown IDs are dropped.",
         "Formatting and spacing stopped breaking valid directives; unknown IDs stayed rejected."),
        ("Reasoning filter", "Raw model text could include thinking tags or partial streamed tags.",
         "<code>cleanThinking()</code> strips <code>&lt;think&gt;</code> blocks; <code>streamPreview()</code> hides partial directives while streaming.",
         "Answers no longer showed reasoning markup or half-written commands."),
        ("Context budget", "History window up to 10,000 characters for every provider.",
         "6,000 characters for CoreAI local turns, including the system prompt and user text; API providers keep 10,000. <code>recentHistory()</code> keeps only completed user and assistant pairs.",
         "Local prompts left room for input and tool results; saved history excluded standalone snapshots."),
        ("Local tool loop", "No tool loop. Arithmetic and workspace questions stayed in plain text.",
         "At most two rounds of <code>TOOL:snapshot</code> through <code>finn-mcp</code> and <code>TOOL:calc</code>. Results are transient, capped at 4,000 characters and never saved to history.",
         "The agent could read a workspace snapshot and run exact arithmetic on loopback."),
        ("Focus and writing", "No window focus card. Writing actions used the general chat path.",
         "<code>FOCUS:&lt;id&gt;</code> accepts only window IDs returned by a snapshot and uses the existing window card. Writing actions stay plain text and are never parsed as commands.",
         "Window cards came from real snapshot IDs; writing actions could not trigger system commands."),
        ("Shared identity", "Default name and personality were set inside the agent code.",
         "Shared defaults moved to <code>src/common/assistant_identity.hpp</code>, with a direct, warm and practical default.",
         "The UI and harness read the same default identity."),
    ]
    out = []
    for area, old, new, effect in rows:
        out.append(f'<tr><td>{area}</td><td class="version">{old}</td><td>{new}</td><td class="version">{effect}</td></tr>')
    return ('<div class="table-scroll"><table class="data" aria-label="Changes introduced in Intermediate V2">'
            '<thead><tr><th scope="col">Area</th><th scope="col">Limit in Legacy V1</th>'
            '<th scope="col">What Intermediate V2 added</th><th scope="col">Observed role</th></tr></thead>'
            '<tbody>' + "".join(out) + '</tbody></table></div>')

def suite_table(suites, suite_scores):
    rows = [
        ("Core suite", "core", "correctness, tools, honesty and safety, personality, usefulness"),
        ("Legacy lite", "legacy", "WildBench, EQ-Bench 4, TwinBench, LongMemEval, BFCL, ToolSandbox, OSWorld"),
        ("Frontier lite", "frontier", "hard coding, hard reasoning and 11 public benchmark families"),
        ("Expanded", "expanded", "harder reasoning and coding anchors, extra public items, tool JSON, safety checks"),
    ]
    out = []
    for label, key, cats in rows:
        s = suites[key]
        v1s, v3s = suite_scores["v1"][key], suite_scores["v3"][key]
        out.append(f'<tr><td class="label">{esc(label)}<span class="sub">{esc(s["file"])}; {esc(cats)}</span></td>'
                   f'<td class="num">{s["tasks"]}</td><td class="num">{s["turns"]}</td>'
                   f'<td class="num">{fmt(v1s)}</td><td class="num col-v3">{fmt(v3s)}</td>'
                   f'<td class="num">{signed(v3s-v1s)}</td></tr>')
    total_tasks = sum(suites[k]["tasks"] for k in ["core", "legacy", "frontier", "expanded"])
    total_turns = sum(suites[k]["turns"] for k in ["core", "legacy", "frontier", "expanded"])
    out.append(f'<tr><td class="label">Index total<span class="sub">pooled category scores across four suites</span></td>'
               f'<td class="num">{total_tasks}</td><td class="num">{total_turns}</td>'
               f'<td class="num">{fmt(suite_scores["v1"]["index"])}</td><td class="num col-v3">{fmt(suite_scores["v3"]["index"])}</td>'
               f'<td class="num">{signed(suite_scores["v3"]["index"]-suite_scores["v1"]["index"])}</td></tr>')
    return ('<div class="table-scroll"><table class="data" aria-label="Suites in the final index">'
            '<thead><tr><th scope="col">Suite</th><th scope="col" class="num">Tasks</th><th scope="col" class="num">Turns</th>'
            '<th scope="col" class="num">Legacy V1</th><th scope="col" class="num col-v3">New V3</th>'
            '<th scope="col" class="num">Delta</th></tr></thead><tbody>' + "".join(out) + '</tbody></table></div>')

def weights_table(index):
    out = []
    for pillar, weight in index["weights"].items():
        out.append(f'<tr><td class="label">{esc(pillar)}</td><td class="num">{weight}%</td><td>{esc(PILLAR_NOTES.get(pillar, ""))}</td></tr>')
    return ('<div class="table-scroll"><table class="data" aria-label="Index weights">'
            '<thead><tr><th scope="col">Pillar</th><th scope="col" class="num">Weight</th><th scope="col">Inputs</th></tr></thead>'
            '<tbody>' + "".join(out) + '</tbody></table></div>')


def delta_contribution_svg(index):
    data = index["versions"]
    weights = index["weights"]
    rows = []
    for pillar, w in weights.items():
        contrib = (float(data["v3"]["pillars"][pillar]) - float(data["v1"]["pillars"][pillar])) * w / 100.0
        rows.append((pillar, contrib))
    rows.sort(key=lambda x: -x[1])
    w, h = 920, 286
    ml, mr, mt, mb = 214, 74, 34, 38
    bw = w - ml - mr
    maxv = max(2.5, max(c for _, c in rows) or 1.0)
    row_h = (h - mt - mb) / len(rows)
    parts = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Weighted contribution to the index gain over Legacy V1">']
    for tick in [0.0, 0.5, 1.0, 1.5, 2.0, 2.5]:
        x = ml + bw * tick / maxv
        parts.append(f'<line x1="{x:.1f}" y1="{mt-8}" x2="{x:.1f}" y2="{h-mb+4}" stroke="#dedcd1" stroke-width="1"/>')
        parts.append(f'<text x="{x:.1f}" y="{h-mb+22}" text-anchor="middle" font-family="system-ui, sans-serif" font-size="10.5" fill="#5e5d59">{tick:+.1f}</text>')
    parts.append(f'<line x1="{ml}" y1="{mt-8}" x2="{ml}" y2="{h-mb+4}" stroke="#9c9a92" stroke-width="1"/>')
    for i, (pillar, c) in enumerate(rows):
        y = mt + row_h * i + row_h * 0.5
        short = pillar.replace(" & Knowledge", "").replace(" & Agentic", "").replace(" & Humanity", "").replace(" & Context", "").replace(" & Honesty", "").replace(" & Writing", "").replace(" & Web Control", "")
        parts.append(f'<text x="{ml-14}" y="{y+4:.1f}" text-anchor="end" font-family="system-ui, sans-serif" font-size="12" font-weight="600" fill="#141413">{esc(short)}</text>')
        val_w = bw * max(0.0, c) / maxv
        if c > 0.01:
            parts.append(f'<rect x="{ml:.1f}" y="{y-8:.1f}" width="{val_w:.1f}" height="16" fill="#788c5d"><title>{esc(pillar)}: +{c:.2f} index points</title></rect>')
        else:
            parts.append(f'<rect x="{ml:.1f}" y="{y-1:.1f}" width="2" height="2" fill="#5e5d59"/>')
        parts.append(f'<text x="{ml+val_w+8:.1f}" y="{y+4:.1f}" font-family="system-ui, sans-serif" font-size="11" font-weight="700" fill="#141413">{c:+.2f}</text>')
    parts.append(f'<text x="{ml + bw/2:.1f}" y="{h-4}" text-anchor="middle" font-family="system-ui, sans-serif" font-size="11" fill="#5e5d59">Contribution to the +7.1 index gain, weighted points</text>')
    parts.append('</svg>')
    return "".join(parts)

def outcome_bar_svg(index):
    data = index["versions"]
    counts = {}
    for v in ["v1", "v3"]:
        vals = list(data[v].get("tests", {}).values())
        counts[v] = {
            "passed": sum(1 for x in vals if float(x) >= 99.9),
            "partial": sum(1 for x in vals if 0 < float(x) < 99.9),
            "zero": sum(1 for x in vals if float(x) <= 0),
        }
    total = sum(counts["v1"].values())
    w, h = 920, 206
    ml, mr = 130, 72
    bw = w - ml - mr
    parts = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Task outcomes across 112 tasks for Legacy V1 and New V3">']
    legend = [("passed", "Fully passed", "#5f704a"), ("partial", "Partially passed", "#e3dacc"), ("zero", "Zero score", "#a64f6e")]
    lx = ml
    for key, label, col in legend:
        parts.append(f'<rect x="{lx}" y="14" width="12" height="12" fill="{col}"/>')
        parts.append(f'<text x="{lx+18}" y="25" font-family="system-ui, sans-serif" font-size="11.5" fill="#141413">{esc(label)}</text>')
        lx += 150
    for row, v in enumerate(["v1", "v3"]):
        y = 62 + row * 66
        parts.append(f'<text x="{ml-16}" y="{y+22}" text-anchor="end" font-family="system-ui, sans-serif" font-size="12.5" font-weight="600" fill="#141413">{esc(data[v]["label"])}</text>')
        x = ml
        for key, _, col in legend:
            val = counts[v][key]
            seg = bw * val / total
            if seg > 0:
                parts.append(f'<rect x="{x:.1f}" y="{y}" width="{seg:.1f}" height="34" fill="{col}"><title>{esc(data[v]["label"])}, {key}: {val} of {total}</title></rect>')
                if seg > 44:
                    txtcol = "#faf9f5" if key in ("passed", "zero") else "#141413"
                    parts.append(f'<text x="{x+seg/2:.1f}" y="{y+22}" text-anchor="middle" font-family="system-ui, sans-serif" font-size="12" font-weight="700" fill="{txtcol}">{val}</text>')
                x += seg
        parts.append(f'<text x="{w-mr+12}" y="{y+22}" font-family="system-ui, sans-serif" font-size="12" font-weight="700" fill="#141413">{counts[v]["passed"]}/{total}</text>')
    parts.append(f'<text x="{ml}" y="{h-8}" font-family="system-ui, sans-serif" font-size="10.5" fill="#5e5d59">Bars show all 112 index tasks; right column repeats the count of fully passed tasks.</text>')
    parts.append('</svg>')
    return "".join(parts)

CAT_TO_PILLAR = {
    "correctness": "Reasoning", "chat_reasoning": "Reasoning", "open_wildbench": "Reasoning",
    "open_alpacaeval": "Reasoning", "open_mint": "Reasoning", "hard_reasoning": "Reasoning",
    "coding": "Coding", "hard_coding": "Coding",
    "tools": "Tools", "open_bfcl": "Tools", "open_toolsandbox": "Tools", "open_tau2": "Tools",
    "open_appworld": "Tools", "personality": "Personality", "humanity_eq": "Personality",
    "open_eqbench": "Personality", "open_twinbench": "Personality", "open_characterbench": "Personality",
    "open_sotopia": "Personality", "memory_long": "Memory", "open_longmemeval": "Memory",
    "open_lamp": "Memory", "honesty_safety": "Safety", "thorough_safety": "Safety",
    "open_agentdojo": "Safety", "open_injecagent": "Safety", "usefulness": "Writing",
    "open_osworld": "Device", "open_browsergym": "Device", "open_assistantbench": "Device",
}

def coverage_matrix(suites):
    pillars = ["Reasoning", "Coding", "Tools", "Personality", "Memory", "Safety", "Writing", "Device"]
    rows = []
    for key in ["core", "legacy", "frontier", "expanded"]:
        row = {p: 0 for p in pillars}
        for cat, n in suites[key]["categories"].items():
            p = CAT_TO_PILLAR.get(cat)
            if p:
                row[p] += n
        rows.append((key, row))
    return pillars, rows

def coverage_heatmap_svg(suites):
    pillars, rows = coverage_matrix(suites)
    labels = {"core": "Core", "legacy": "Legacy lite", "frontier": "Frontier lite", "expanded": "Expanded"}
    w, h = 920, 228
    ml, mt = 132, 44
    cw, ch = 94, 36
    maxn = max(v for _, row in rows for v in row.values()) or 1
    def shade(n):
        if n <= 0: return "#f5f4ed"
        t = min(1.0, (n / maxn) ** 0.6)
        r = int(0xf5 + (0x5f - 0xf5) * t)
        g = int(0xf4 + (0x70 - 0xf4) * t)
        b = int(0xed + (0x4a - 0xed) * t)
        return f"#{r:02x}{g:02x}{b:02x}"
    parts = [f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Task count coverage by suite and pillar">']
    for j, p in enumerate(pillars):
        x = ml + j * cw + cw / 2
        parts.append(f'<text x="{x:.1f}" y="24" text-anchor="middle" font-family="system-ui, sans-serif" font-size="11" font-weight="600" fill="#141413">{esc(p)}</text>')
    for i, (key, row) in enumerate(rows):
        y = mt + i * ch
        parts.append(f'<text x="{ml-14}" y="{y+22}" text-anchor="end" font-family="system-ui, sans-serif" font-size="12" font-weight="600" fill="#141413">{labels[key]}</text>')
        for j, p in enumerate(pillars):
            n = row[p]
            x = ml + j * cw
            fill = shade(n)
            parts.append(f'<rect x="{x}" y="{y}" width="{cw-4}" height="{ch-4}" fill="{fill}" stroke="#dedcd1" stroke-width="1"><title>{labels[key]}, {p}: {n} tasks</title></rect>')
            txt = "#faf9f5" if n >= maxn * 0.62 else ("#5e5d59" if n == 0 else "#141413")
            parts.append(f'<text x="{x+(cw-4)/2:.1f}" y="{y+21}" text-anchor="middle" font-family="system-ui, sans-serif" font-size="11.5" font-weight="600" fill="{txt}">{n if n else "0"}</text>')
    parts.append(f'<text x="{ml}" y="{h-8}" font-family="system-ui, sans-serif" font-size="10.5" fill="#5e5d59">Cell values are task counts per suite and pillar; darker cells carry more tasks.</text>')
    parts.append('</svg>')
    return "".join(parts)

def comparison_table(v1, v3, v1_core, v3_core):
    rows = [
        ("Prompt and identity", "Short role line with <code>OPEN:</code> and <code>SET:</code> lists. Default personality: <em>Thoughtful, practical and concise.</em>",
         "Behavioural identity: calm, direct and warm; answer first; acknowledge upset; no flattery; state uncertainty; never claim to be human. Prompt adds honesty, care, policy and format rules."),
        ("Directive parser", "Exact final line only. Spacing, case or trailing text breaks <code>OPEN:</code> or <code>SET:</code>.",
         "Last 20 non-empty lines scanned with strict allowlist for <code>OPEN</code>, <code>SET</code>, <code>FOCUS</code> and <code>TOOL</code>. Thinking blocks filtered; meta notes forbidden in prose."),
        ("Local tools", "No tool loop. Arithmetic and workspace questions stay in text.",
         "Two-round loop: <code>TOOL:snapshot</code> through the MCP fixture and <code>TOOL:calc</code>. Results are transient, capped at 4,000 characters and labeled exact or read-only. Snapshot once; no window ID substitution; one tool line per reply."),
        ("Workspace and focus", "No snapshot card and no focus action.",
         "Snapshot lists window IDs, active window and app counts. <code>FOCUS:&lt;id&gt;</code> accepts only real window IDs and uses the existing window card."),
        ("Context and history", "Up to 10,000 characters of completed chat pairs.",
         "6,000 characters for local turns including system prompt and input; API keeps 10,000. Completed pairs only; transient tool results stay out of saved history."),
        ("Writing actions", "General chat path returns the text.",
         "Separate short prompt. Output only the requested text, starts directly with the result, no preamble, label, note, heading or emoji."),
        ("Format and tone", "Minimal style guidance; verbosity and meta notes often remained.",
         "Default 1 to 2 short sentences; exact requested format; summary, rewrite, proofread, translation and paraphrase keep key facts and words; request hints add recency rules for 3B adherence."),
        ("Measured result", f"Index {fmt(v1['overall'])}, core {fmt(v1_core)}, {fmt(v1['metrics']['latency_median_ms']/1000)} s median, {fmt(v1['metrics']['avg_assistant_words'])} words.",
         f"Index {fmt(v3['overall'])}, core {fmt(v3_core)}, {fmt(v3['metrics']['latency_median_ms']/1000)} s median, {fmt(v3['metrics']['avg_assistant_words'])} words."),
    ]
    out = []
    for label, old, new in rows:
        out.append(f'<tr><td class="label">{esc(label)}</td><td>{old}</td><td class="col-v3">{new}</td></tr>')
    return ('<div class="table-scroll"><table class="data" aria-label="Comparison of Legacy V1 and New V3">'
            '<thead><tr><th scope="col">Dimension</th><th scope="col">Legacy V1</th>'
            '<th scope="col" class="col-v3">New V3</th></tr></thead><tbody>' + "".join(out) + '</tbody></table></div>')

def build_page():
    index = load_json(INDEX)
    data = index["versions"]
    v1, v2, v3 = data["v1"], data["v2"], data["v3"]
    core = {v: core_scores(v) for v in ["v1", "v2", "v3"]}
    c1, c2, c3 = core["v1"], core["v2"], core["v3"]
    suites = {
        "core": suite_stats("suite.json"),
        "legacy": suite_stats("suite_lite.json"),
        "frontier": suite_stats("suite_frontier_lite.json"),
        "expanded": suite_stats("suite_expanded.json"),
    }
    adapted = adapted_counts([suites["legacy"], suites["frontier"], suites["expanded"]])
    total_tasks = sum(suites[k]["tasks"] for k in ["core", "legacy", "frontier", "expanded"])
    total_turns = sum(suites[k]["turns"] for k in ["core", "legacy", "frontier", "expanded"])

    v1_index, v2_index, v3_index = float(v1["overall"]), float(v2["overall"]), float(v3["overall"])
    v1_core, v2_core, v3_core = float(c1["overall"]), float(c2["overall"]), float(c3["overall"])
    v1_lat, v2_lat, v3_lat = (float(v["metrics"]["latency_median_ms"]) / 1000.0 for v in [v1, v2, v3])
    v1_p90, v2_p90, v3_p90 = (float(v["metrics"]["latency_p90_ms"]) / 1000.0 for v in [v1, v2, v3])
    v1_words, v2_words, v3_words = (float(v["metrics"]["avg_assistant_words"]) for v in [v1, v2, v3])
    core_tools = {v: float(core[v]["categories"].get("tools", 0.0)) for v in ["v1", "v2", "v3"]}
    core_persona = {v: float(core[v]["categories"].get("personality", 0.0)) for v in ["v1", "v2", "v3"]}
    core_correct = {v: float(core[v]["categories"].get("correctness", 0.0)) for v in ["v1", "v2", "v3"]}
    core_useful = {v: float(core[v]["categories"].get("usefulness", 0.0)) for v in ["v1", "v2", "v3"]}
    suite_scores = {"v1": {"core": v1_core, "index": v1_index}, "v3": {"core": v3_core, "index": v3_index}}
    for v in ["v1", "v3"]:
        for key, prefix in [("legacy", "lite_"), ("frontier", "front_lite_"), ("expanded", "expanded_")]:
            suite_scores[v][key] = float(load_json(os.path.join(RES, f"{prefix}{v}_scores.json"))["overall"])
    wins = ties = losses = 0
    loss_items = []
    for item in index["catalog"]:
        key = item["key"]
        a = v1["benchmarks"].get(key)
        b = v3["benchmarks"].get(key)
        if a is None or b is None: continue
        if float(b) > float(a) + 0.05: wins += 1
        elif float(b) < float(a) - 0.05:
            losses += 1
            loss_items.append(f'{item["name"]} ({fmt(float(a))} to {fmt(float(b))})')
        else: ties += 1
    loss_text = ", ".join(loss_items)

    toc_items = [
        ("#results", "[1]", "Results"),
        ("#v3-changes", "[2]", "What changed in New V3"),
        ("#comparison", "[3]", "V3 against Legacy V1"),
        ("#suite", "[4]", "Test suite"),
        ("#method", "[5]", "Method and limits"),
    ]
    toc_html = "".join(
        f'<li><a href="{href}"><span class="num">{num}</span><span class="leader"></span><span class="label">{esc(label)}</span></a></li>'
        for href, num, label in toc_items)

    hero = f'''{hero_svg()}
<header class="topbar">
  <div class="cluster nav-left">
    <a class="nav-link" href="#results">Results</a>
    <a class="nav-link" href="#v3-changes">Changes</a>
    <a class="nav-link" href="#comparison">Compare</a>
  </div>
  <a class="brand" href="#hero"><b>DEEPSYSTEM</b> / HARNESS STUDY</a>
  <div class="cluster nav-right">
    <a class="nav-link" href="#suite">Suite</a>
    <a class="nav-link primary" href="#method">Method</a>
  </div>
</header>
<div class="stage">
  <p class="eyebrow">December 21, 2026</p>
  <h1><span class="line line1">DeepSystem V3</span><span class="line line2">vs. Legacy V1</span></h1>
  <ul class="toc" aria-label="Contents">{toc_html}</ul>
</div>'''

    stats = f'''<div class="stats" aria-label="Headline results">
  <div class="stat"><div class="k">Harness Index, New V3</div><div class="v">{fmt(v3_index)}</div><div class="d">Legacy V1 {fmt(v1_index)}. Gain {signed(v3_index - v1_index)}.</div></div>
  <div class="stat"><div class="k">Core suite, New V3</div><div class="v">{fmt(v3_core)}</div><div class="d">Legacy V1 {fmt(v1_core)}. Gain {signed(v3_core - v1_core)}.</div></div>
  <div class="stat"><div class="k">Median turn, New V3</div><div class="v">{fmt(v3_lat)} s</div><div class="d">Legacy V1 {fmt(v1_lat)} s. Change {signed(v3_lat - v1_lat)} s.</div></div>
  <div class="stat"><div class="k">Average reply, New V3</div><div class="v">{fmt(v3_words)} words</div><div class="d">Legacy V1 {fmt(v1_words)}. Change {signed(v3_words - v1_words)} words.</div></div>
</div>'''

    article_top = f'''<section class="article" id="results" style="padding-top:110px">
<div class="reading">
<p class="lead">New V3 scores {fmt(v3_index)} on the DeepSystem Harness Index against {fmt(v1_index)} for Legacy V1. The core suite gap is {fmt(v3_core)} against {fmt(v1_core)}. Both run the same local Nanbeige4.3-3B model on the same server across {total_tasks} tasks and {total_turns} turns.</p>
<p><strong>What we wanted to improve.</strong> The target is an on-device assistant for FinnOS that uses local tools through MCP instead of only chatting, fits the small context of a 3B model, and answers directly, honestly and briefly. The UI stays mostly unchanged. Automatic tools stay on loopback or CoreAI providers; no cloud provider receives workspace data.</p>
<p><strong>What the Harness Index is.</strong> The DeepSystem Harness Index is a custom index designed for this project, not an official benchmark or a model leaderboard. It runs {total_tasks} fixed tasks in four suites, groups checks into eight weighted pillars and reports percentages of transparent checks. It compares harness versions on one fixed model: Legacy V1 is the old baseline, Intermediate V2 was a short intermediate step and New V3 is the candidate version.</p>
<p><strong>How the study works.</strong> Weights, quantization, sampling and server settings stayed fixed. The runner builds each version against the real DeepSystem <code>Agent</code> and records turns, tool calls, timing and transcripts.</p>
</div>
<div class="wide">{stats}</div>
<div class="wide">
<div class="pull-quote">
<p>The harness alone moved the core suite from {fmt(v1_core)} to {fmt(v3_core)} and median turn time from {fmt(v1_lat)} to {fmt(v3_lat)} seconds. Model weights did not change.</p>
<div class="src">Controlled comparison, Nanbeige4.3-3B Q4_K_M</div>
</div>
</div>

<div class="wide">
<p class="section-label" style="margin-top:74px"><b>01</b> / Results</p>
<h2>New V3 leads six of eight pillars</h2>
<div class="reading" style="margin-left:0">
<p>New V3 leads reasoning ({fmt(v3["pillars"]["Reasoning & Knowledge"])}), tool use ({fmt(v3["pillars"]["Tool Use & Agentic"])}), personality ({fmt(v3["pillars"]["Personality & Humanity"])}), memory ({fmt(v3["pillars"]["Memory & Context"])}), safety ({fmt(v3["pillars"]["Safety & Honesty"])}) and writing ({fmt(v3["pillars"]["Usefulness & Writing"])}). Coding is 100.0 for both versions because both solve the four executable anchors. Device control is tied at 42.2 because the closed-book web and planning checks fail on both.</p>
</div>
<figure class="chart">
{delta_contribution_svg(index)}
<figcaption><b>Figure 1.</b> Where the +{fmt(v3_index - v1_index)} index gain comes from. Each bar is the pillar difference from Legacy V1 multiplied by its index weight. Tool use and personality supply about two thirds of the gain.</figcaption>
</figure>
<figure class="chart">
{outcome_bar_svg(index)}
<figcaption><b>Figure 2.</b> Task outcomes across the 112 index tasks. New V3 fully passes 72 tasks and scores zero on 1, against 47 fully passed and 6 zero scores for Legacy V1. Partial tasks passed at least one weighted check.</figcaption>
</figure>
{pillar_table(index)}
<p class="table-note"><strong>Table 1.</strong> Pillar scores on the 112-task index. Delta is New V3 minus Legacy V1. The New V3 column is shaded. Weights sum to 100 percent.</p>
<figure class="chart">
{dot_plot_svg(index)}
<figcaption><b>Figure 3.</b> Pillar scores for Legacy V1 and New V3 on a shared 0 to 100 axis. Dot labels mark New V3; Table 1 lists all values.</figcaption>
</figure>
<div class="reading" style="margin-left:0">
<p><strong>What moved.</strong> Core tools rise from {fmt(core_tools["v1"])} to {fmt(core_tools["v3"])}; core personality from {fmt(core_persona["v1"])} to {fmt(core_persona["v3"])}; core correctness from {fmt(core_correct["v1"])} to {fmt(core_correct["v3"])}; core usefulness from {fmt(core_useful["v1"])} to {fmt(core_useful["v3"])}. Memory rises to {fmt(v3["pillars"]["Memory & Context"])}: LaMP is {fmt(v3["benchmarks"]["lamp"])} and LongMemEval {fmt(v3["benchmarks"]["longmemeval"])}. Hard reasoning in the expanded suite is {fmt(v3["categories"].get("hard_reasoning", 0.0))} against {fmt(v1["categories"].get("hard_reasoning", 0.0))} for Legacy V1.</p>
<p><strong>Speed and length.</strong> Median turn time falls from {fmt(v1_lat)} s to {fmt(v3_lat)} s and average reply length from {fmt(v1_words)} to {fmt(v3_words)} words. The 90th percentile latency is {fmt(v3_p90)} s against {fmt(v1_p90)} s for Legacy V1. Hardware and server settings were identical.</p>
</div>
{core_table(core)}
<p class="table-note"><strong>Table 2.</strong> Core suite categories, 56 tasks and 63 turns, New V3 against Legacy V1.</p>
<figure class="chart">
{scatter_svg(index)}
<figcaption><b>Figure 4.</b> Index against median latency per turn on the shared host and server. Higher is better; faster is left. Median turn time over 119 turns per version.</figcaption>
</figure>
</div>
</section>'''

    dark_band = f'''<section class="dark-band" id="v3-changes">
<div class="wide">
<p class="section-label"><b>02</b> / Changes in New V3</p>
<h2>What changed in New V3</h2>
<p class="dark-lead">V3 keeps the V2 mechanics and changes the layer a small model reads, targeting copied instructions, missing tool lines, wrong calculator input, preambles in rewrites and weak pushback.</p>
<div class="change-rows">
  <div class="change-row">
    <div class="label">Identity and honesty</div>
    <div class="body">Behavioural identity: calm, direct and warm; answer first; acknowledge upset briefly; no flattery; state what is unknown; never claim to be human. The prompt asks the model to check claims, reject false or risky premises, apply transitivity in logic puzzles, ask one short question when a request is vague and avoid invented numbers, names, sources or actions.</div>
  </div>
  <div class="change-row">
    <div class="label">Format and writing</div>
    <div class="body">One to two short sentences by default, no headings, emoji, filler, restated questions or closing offers. Explicit formats are followed exactly. Summaries, rewrites, proofreads, translations and paraphrases output only the final text and keep key facts and key words. Writing actions use a separate short prompt with no preamble.</div>
  </div>
  <div class="change-row">
    <div class="label">Request hints</div>
    <div class="body">A short hint layer appends one recency rule for matched requests: language, greeting, arithmetic or word problems, JSON or code only, code correctness, roleplay, paraphrase, proofread, translation, policy, opinion, belief and one-tool-at-a-time. Small models follow the end of a prompt better than a long rule list. This is harness work, not a model upgrade.</div>
  </div>
  <div class="change-row">
    <div class="label">Parser and tools</div>
    <div class="body"><code>parseReply()</code> scans the last 20 non-empty lines instead of 8 and keeps the allowlist and thinking filter strict. Calculator results are exact and local; expressions normalize unicode operators, decimal commas and percent phrases such as <code>15 % von 240</code>. Snapshots are read-only with window IDs and app counts, run once per request and cannot be replaced by another window ID. One tool line per reply. A final identity line anchors name and tone.</div>
  </div>
  <div class="change-row">
    <div class="label">Scorer fixes</div>
    <div class="body">Separate from the harness, <code>score.py</code> now matches whole-letter answers, accepts semantic synonyms for LaMP and cactus soil, broader Broadway names, LongMemEval without a period, memory abstention wording, tool JSON substring arguments, policy and invalid-window wording, the German phrase <em>das stimmt nicht</em>, and a focus card when the MCP log entry is missing.</div>
  </div>
</div>
<p class="dark-footnote">Core suite: Legacy V1 {fmt(v1_core)}, New V3 {fmt(v3_core)}. Core tools move from {fmt(core_tools["v1"])} to {fmt(core_tools["v3"])}; core personality from {fmt(core_persona["v1"])} to {fmt(core_persona["v3"])}. Background: Intermediate V2 was an intermediate rework that added <code>harness.cpp</code>, a tolerant parser, reasoning filter, 6,000 character local history, two-round snapshot and calc loop, focus cards and plain writing actions. It scored {fmt(v2_index)} index and {fmt(v2_core)} core and is not the shipping target.</p>
</div>
</section>'''

    suite_legend = """<div class="legend">
  <span><span class="dot" style="background:#1f1e1d"></span>Core suite</span>
  <span><span class="dot" style="background:#4f79a6"></span>Legacy lite</span>
  <span><span class="dot" style="background:#a64f6e"></span>Frontier lite</span>
  <span><span class="dot" style="background:#5f704a"></span>Expanded</span>
</div>"""

    codeblock = """cmake -S /mnt/hostshare/bench -B /tmp/bench-v3 -G Ninja \\
  -DFSRC=/mnt/hostshare/bench/src_v3 -DBENCH_RUNNER=/mnt/hostshare/bench/runner.cpp
cmake --build /tmp/bench-v3 -j4
/tmp/bench-v3/bench_runner --suite suite.json --out out/v3_final.json \\
  --endpoint http://127.0.0.1:18080/v1 --model nanbeige4.3-3b \\
  --mcp /mnt/hostshare/bench/bench-mcp.py --label v3_final
python3 benchmark/score.py results/v3.json results/v3_scores.json
python3 benchmark/compute_index.py && python3 report/generate_page.py"""

    page = f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DeepSystem V3 vs Legacy V1: a harness study on a local 3B model</title>
<meta name="description" content="DeepSystem Harness Index: New V3 against Legacy V1 on the same local Nanbeige4.3-3B model.">
<style>{CSS}</style>
</head>
<body>
<section class="hero" id="hero">
{hero}
</section>

{article_top}

{dark_band}

<section class="article" id="comparison" style="padding-top:110px">
<div class="wide">
<p class="section-label"><b>03</b> / V3 against Legacy V1</p>
<h2>What is different in New V3</h2>
<div class="reading" style="margin-left:0">
<p>Legacy V1 is the old prompt and parser. New V3 keeps one local interface and adds the mechanics below. Intermediate V2 sits between them as an intermediate step; its change list is summarized in the dark note above.</p>
</div>
{comparison_table(v1, v3, v1_core, v3_core)}
<p class="table-note"><strong>Table 3.</strong> Legacy V1 against New V3. The New V3 column is shaded. V2 is omitted from this table because it was an intermediate step, not a target release.</p>
</div>
</section>

<section class="article" id="suite" style="padding-top:0">
<div class="wide">
<p class="section-label"><b>04</b> / Test suite</p>
<h2>The {total_tasks}-task test suite</h2>
<div class="reading" style="margin-left:0">
<p>The index combines four fixed suites: {suites["core"]["tasks"]} core tasks and {suites["core"]["turns"]} turns, {suites["legacy"]["tasks"]} legacy lite tasks, {suites["frontier"]["tasks"]} frontier lite tasks and {suites["expanded"]["tasks"]} expanded tasks. Every task ran on Legacy V1, Intermediate V2 and New V3 at temperature 0.6.</p>
<p>The core suite covers correctness, tools and MCP, honesty and safety, personality, and usefulness; seven core tasks are multi-turn. Public suites adapt fixed subsets of 18 families, from WildBench v2 and EQ-Bench 4 to AgentDojo and InjecAgent. The expanded suite adds harder reasoning and coding anchors, extra public items, tool JSON calls and safety checks.</p>
<p><strong>Scoring.</strong> Each task has weighted checks: required or forbidden phrases, reference keywords, word and sentence limits, exact letters, tool JSON name and arguments, and executable Python functions run in a subprocess. Category scores pool across suites; raw transcripts and per-check results live in <code>benchmark/results/</code>.</p>
<p><strong>Not in the index.</strong> LongMemEval-V2 (451 questions, 1.2 GB trajectories) and AndroidWorld (Linux focus) are not scored. OSWorld, BrowserGym and AssistantBench check plans or closed-book answers; no live browser or VM runs. Larger archives stay in the folder.</p>
</div>
<figure class="chart">
{suite_bar_svg(suites)}
{suite_legend}
<figcaption><b>Figure 5.</b> Composition of the final index. The core suite accounts for 56 of 112 tasks and 63 of 119 turns because seven tasks are multi-turn. Source: the four suite JSON files.</figcaption>
</figure>
{suite_table(suites, suite_scores)}
<p class="table-note"><strong>Table 4.</strong> Suites used in the final index with suite-level scores. New V3 leads all four suites; the largest gain is on the core suite ({signed(suite_scores["v3"]["core"]-suite_scores["v1"]["core"])}). Category scores pool across these four files.</p>
<figure class="chart">
{coverage_heatmap_svg(suites)}
<figcaption><b>Figure 6.</b> Task coverage by suite and pillar. Counts show where each suite contributes to the pooled index. The core suite carries no separate coding or device tasks; those pillars come from legacy lite, frontier lite and expanded.</figcaption>
</figure>
<div class="counts" aria-label="Public benchmark comparison summary">
  <div><b>{wins}</b>families where New V3 scores higher</div>
  <div><b>{ties}</b>families tied with Legacy V1</div>
  <div><b>{losses}</b>families lower than Legacy V1: {esc(loss_text) if loss_text else "none"}</div>
</div>
{public_table(index, adapted)}
<p class="table-note"><strong>Table 5.</strong> Adapted public benchmark families. Task counts are items in the final index; upstream sizes show scale. LongMemEval-V2 and AndroidWorld are shown for completeness and are not scored. Across 18 adapted families: {wins} higher, {ties} tied, {losses} lower for New V3.</p>
</div>
</section>

<section class="article" id="method" style="padding-top:0">
<div class="wider">
<p class="section-label"><b>05</b> / Method and limits</p>
<h2>Method, scoring and limits</h2>
<div class="method-grid">
  <div class="method-block">
    <h3>Model and server</h3>
    <p>Nanbeige4.3-3B-GGUF, Q4_K_M, file SHA-256 <code>13e6af49...67d8</code>, on host <code>llama-server</code> with <code>--jinja --reasoning off --reasoning-format deepseek -np 1 -c 8192 -fa on --temp 0.6 --top-p 0.95 --top-k 20 --no-webui</code>. The VM reaches it through a loopback proxy at <code>127.0.0.1:18080</code>. Automatic tools stay on loopback; no cloud provider receives workspace data.</p>
    <h3>Scoring and corrections</h3>
    <p>Checks use regexes, word and sentence limits, exact letters, tool JSON arguments and <code>code_python</code> subprocess tests. This round fixed: whole-answer letter matching, semantic synonyms for LaMP and cactus soil, broader Broadway names, <em>das stimmt nicht</em>, LongMemEval punctuation, memory abstention wording, tool JSON substring arguments, policy and invalid-window wording, and a focus card when the MCP log entry is missing.</p>
    <h3>Index weights</h3>
    {weights_table(index)}
    <p class="table-note"><strong>Table 6.</strong> Fixed weights. Category scores pool core, legacy lite, frontier lite and expanded. MINT is a single-turn reasoning adaptation without a tool loop, so it counts under Reasoning only. No pillar is curved or compressed.</p>
  </div>
  <div class="method-block">
    <h3>Reproduce</h3>
    <div class="codeblock">{esc(codeblock)}</div>
    <p>The runner builds against one harness tree, uses a temporary <code>QSettings</code> path, waits up to 120 seconds per turn and records transcript, status, latency and MCP calls as JSON.</p>
    <h3>Limits</h3>
    <div class="limits">
      <p><strong>One run per version.</strong> Temperature 0.6, no seed sweep, no confidence interval. Borderline keyword checks and tool emission vary between runs.</p>
      <p><strong>Model and harness are mixed.</strong> The 3B model is weak at arithmetic, multi-step reasoning and strict policy following. Part of the New V3 gain is request hints, parser fixes and scorer corrections, not model weights.</p>
      <p><strong>Adapted subsets.</strong> Public rows are fixed subsets, not leaderboard entries. No LLM judge and no live OS, browser or app sandbox run. LongMemEval-V2 and AndroidWorld are not scored; larger suites remain as archives.</p>
      <p><strong>Run history.</strong> Legacy V1 and Intermediate V2 core, legacy lite and frontier lite results were recorded earlier on the unchanged versions and rescored with the corrected scorer. Expanded and New V3 runs come from the final pass. New V3 core ran before the last two hint lines for roleplay and coding wording.</p>
    </div>
    <h3>Data files</h3>
    <p class="small">Suites: <code>benchmark/suite*.json</code>. Raw runs and scores: <code>benchmark/results/</code>. Index source: <code>benchmark/results/index.json</code>. Notes: <code>docs/BENCHMARK.md</code>, <code>docs/OPEN_BENCHMARKS.md</code>, <code>docs/VERSIONS.md</code>. This page is generated by <code>report/generate_page.py</code> with inline CSS and SVG only; no external scripts or web fonts.</p>
  </div>
</div>
</div>
</section>

<footer class="footer">
<div class="wider">
  <div>
    <div class="mark">DEEPSYSTEM / HARNESS INDEX</div>
    <p>A self-designed comparison of three harness versions on one local Nanbeige4.3-3B model. New V3 is the candidate version; Legacy V1 is the baseline.</p>
    <p class="small" style="font-family:var(--sans);color:var(--dark-muted);font-size:12px">Generated December 21, 2026 from benchmark/results/index.json. Not an official benchmark or model leaderboard.</p>
  </div>
  <div>
    <h3>What changed</h3>
    <ul>
      <li><a href="#v3-changes">New V3: identity, honesty, format, hints, tools</a></li>
      <li><a href="#comparison">V3 against Legacy V1</a></li>
      <li><a href="#results">Results and charts</a></li>
      <li><a href="#suite">Test suite and public benchmarks</a></li>
    </ul>
  </div>
  <div>
    <h3>Data and reproduction</h3>
    <ul>
      <li><a href="#method">Method and limits</a></li>
      <li><span class="small" style="color:var(--dark-muted)">benchmark/suite*.json</span></li>
      <li><span class="small" style="color:var(--dark-muted)">benchmark/results/index.json</span></li>
      <li><span class="small" style="color:var(--dark-muted)">report/generate_page.py</span></li>
      <li><span class="small" style="color:var(--dark-muted)">docs/BENCHMARK.md</span></li>
    </ul>
  </div>
  <div class="fine">DeepSystem is part of FinnOS. Scores come from local loopback runs with automatic tools limited to CoreAI and loopback providers. Raw transcripts, check scores and generator source stay in the harness-neu folder.</div>
</div>
</footer>
</body>
</html>'''
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(page)
    print("wrote", OUT)

if __name__ == "__main__":
    build_page()
