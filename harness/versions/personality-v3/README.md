# New V3

New V3 builds on V2 and applies the findings from `docs/RESEARCH.md` plus fixes from the V1/V2 baseline. Model weights, UI pages and storage are unchanged.

## Changes against V2

1. `assistant_identity.hpp`: a behavioural default description. Calm, direct and warm; plain everyday words; answer the real question first; acknowledge upset briefly; do not flatter; state uncertainty; keep replies short; never claim to be human.
2. `harness.cpp` system prompt:
   - Sections: `Who you are`, `How you answer`, `Judgment and honesty`, `Care`, `System actions`, `Local tools`, `Identity anchor`.
   - Style: 1 to 3 short sentences by default, no headings, no emoji, no stock phrases, no restating the question, no standard closing offer, lists only when useful.
   - Honesty: test claims instead of agreeing; contradict false or risky premises plainly; ask one short question when a request is ambiguous; name missing facts; avoid invented numbers, names, sources, tool output or actions.
   - Care: one short acknowledgement before balanced advice and a next step; recommend professional help for serious risk.
   - Tool and action rules: one directive line per reply, local tools only on loopback or CoreAI, never claim an action finished. Internal names such as `OPEN`, `SET`, `FOCUS` and `TOOL` are forbidden in normal prose.
   - Format and notes: use supplied notes first; follow the requested output format and required tool arguments; output only the final text on rewrite, proofread, translation and paraphrase tasks; refuse actions forbidden by a supplied policy.
   - Identity anchor at the end of the prompt to reduce persona drift.
3. `harness.cpp` parser: directives are read from the last 20 non-empty lines, so a trailing comment no longer drops a valid `TOOL:` or `OPEN:` line. The allowlist stays strict and reasoning blocks are filtered.
4. `agent.cpp` and `agent.hpp`:
   - `appendToolResult(result, exact)`: calculator output is marked as exact local data so the model does not recompute or contradict it. Workspace snapshots are marked as read-only observations with `Window id N: App · Title (active)`, window count and app count, which lets the model form `FOCUS:N` correctly.
   - Writing actions use a short system prompt that asks for output only, with no preamble, notes, headings or emoji.
   - Language rule: reply in the user's language unless asked to translate. Meta notes such as `Command: none` are forbidden.
   - Tool loop stays at 2 rounds and only runs on CoreAI or loopback providers.
5. After the first frontier run scored 63.8, the prompt added the output-only rewrite rule and the policy refusal rule.
6. Final refinement adds a compact request-hint layer (language, format, summary, rewrite, proofread, policy, opinion and tool hints), a snapshot at-most-once rule, percentage normalisation in the calculator, and fairer semantic synonyms in the scorer. Legacy V1 is the old baseline, Intermediate V2 was a step between versions, and New V3 is this current version.

## Expected effects

- Less sycophancy and fewer invented facts.
- Shorter answers that are easier to act on.
- Stable identity and language across turns.
- More reliable tool lines and exact calculator results.
- Lower latency and fewer output tokens through shorter replies.

## Files

`agent.cpp`, `agent.hpp`, `harness.cpp`, `harness.hpp`, `assistant_identity.hpp`, `coreai.cpp`, `coreai.hpp`, `desktop.hpp`, `diff-vs-v2.diff`.
