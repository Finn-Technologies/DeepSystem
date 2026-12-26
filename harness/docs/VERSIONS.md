# Harness versions

The three source snapshots are in `versions/`. The full repository files live in `finn os`.

| Feature | Legacy V1 (`fdd3a0c2`) | Intermediate V2 | New V3 |
| :--- | :--- | :--- | :--- |
| Default name | FinnIntelligence | FinnIntelligence | FinnIntelligence |
| Default personality | "Thoughtful, practical and concise." | "Direct, warm and practical..." | behavioural description: calm, direct, warm, plain words, no flattery, no human pretence |
| System prompt | name, personality, app and preference list | role, style, date, actions, local tools | who you are, how you answer, judgement and honesty, care, commands, identity anchor |
| Reasoning filter | no | yes | yes |
| History budget | 10,000 chars | 6,000 chars for CoreAI, 10,000 for API | same as V2 |
| Action parsing | exact last line | tolerant allowlist, trailing line only | tolerant allowlist, scans last 20 non-empty lines |
| Tool loop | none | snapshot and calc, max 2 steps | same as V2, calculator marked exact, workspace read-only |
| Writing actions | plain prompts | plain prompts | dedicated short prompt, output only |
| Notes and format rules | none | none | request hints for language, format, summaries, rewrites, policy, opinion, tools; exact format rules |
| Identity anchor | none | none | yes, final line of system prompt |

## Changes that came from the first benchmark round

1. Tool lines with trailing comments were lost by the V2 parser. New V3 scans the last twenty non-empty lines.
2. The label "Tool result (untrusted)" made the model doubt a correct calculator result. V3 marks calculator output as exact and local.
3. The snapshot text had no window ID, so `FOCUS:12` could not be formed. V3 emits `Window id 12: Notes · Weekly plan (active)` and app counts.
4. V2 exposed command names in normal replies. V3 forbids meta notes and command syntax in prose.
5. Legacy V1 and Intermediate V2 answers to simple questions hit the 512-token limit. New V3 defaults to 1 to 2 short sentences, with no headings, emoji or closing offers.
6. New V3 keeps a dedicated short prompt for writing actions instead of the full chat prompt.
7. New V3 adds request-specific hints, a snapshot at-most-once rule, percentage normalisation for the calculator, and fairer scorer synonyms for semantic paraphrases.

## Snapshot files

- `versions/alt-harness-v1/`: `agent.cpp`, `agent.hpp`, `coreai.*`, `desktop.hpp`
- `versions/harness-v2/`: the same files plus `harness.cpp`, `harness.hpp`, `assistant_identity.hpp`
- `versions/personality-v3/`: the final files and `diff-vs-v2.diff`

## Names

- **Legacy V1**: the old harness from commit `fdd3a0c2`. It is kept as the baseline, not as the target design.
- **Intermediate V2**: the first harness rework. It was an intermediate step and is not the current version.
- **New V3**: the current version, built on V2 with the research-based personality, honesty rules, parser fixes and request hints.
