# Research notes for the DeepSystem harness

Run date: 2026-12-21

This is the working summary of 27 sources reviewed for the personality and harness work. The longer German source notes are kept in `RESEARCH_DE.md`. Two publisher pages (PNAS and Wiley) blocked full text with HTTP 403; their abstracts were read through OpenAlex.

## What the sources say

### Sycophancy and honesty

- Boruah et al. (Discover AI, 2026): a hybrid prompt with warm framing, growth mindset, balanced perspective and explicit anti-sycophancy guardrails raised positive affect and self-efficacy and produced the lowest coded sycophancy in a 238-person RCT. The useful rules are: acknowledge first, give a balanced view, challenge risky or false claims gently, name professional help for serious risk.
- AISI (2026): how the user phrases a claim changes sycophancy. Questions produce near-zero sycophancy; confident beliefs ("I am convinced") produce the most. Reframing an input as a question reduces agreement more than simply telling the model not to be sycophantic.
- Zhou et al. (2024): models rarely express uncertainty when wrong and remain overconfident; about 47% of confident answers in their study were wrong. Users rely on confident answers whether or not a hedge is present.
- Tao et al. (2025) and Tahermazandarani et al. (2026): linguistic hedges are a cheap confidence signal, and prompting alone does not fix calibration under missing information. The harness should state unknown facts plainly and never invent numbers, names, sources or tool results.

### Personality, character and drift

- Huang et al. (2025): Big Five persona prompts work better with natural-language behavioural descriptions (BFI-2 Expanded) than with adjective lists. Concrete behaviour predicts behaviour in risk and moral vignettes better.
- Leins et al. (2026): persona drift over 28 turns fell most with behaviour-specific static reminders (87%), less with reinjection and reflective reminders. No method removed drift.
- Dash et al. (2025): political and identity-heavy personas produce motivated reasoning, reducing veracity discernment by up to 9%. A narrow assistant role avoids this failure.
- Du et al. (TwinVoice, ACL 2026): persona simulation is uneven across tone, memory and syntactic style. Persona benchmarks need several dimensions, not one score.
- Ogunsola (2026): the PACE framework describes co-evolution between user and agent and asks for transparency, autonomy support and user control.

### Natural language and human likeness

- Çalık and Akkuş (2025): DPO training on conversational pairs made models sound more human without benchmark loss. At prompt level this means plain everyday wording, short sentences, empathy and fewer stiff AI disclaimers.
- Maitra et al. (2025): dialogue act distributions differ from human conversation; acknowledgements and backchannels are hard for models.
- Kandra et al. (2025): LLMs align syntax with their partner over a conversation. The assistant should match language and rhythm without copying opinions.
- Hassan et al. (2024): inserted disfluencies raise perceived spontaneity in speech but lower intelligibility. For text, artificial filler is not useful.
- Yakura et al. (2025, via The Language Closet): LLM-preferred words spread into human speech. The prompt avoids stock AI words and repeated filler.
- Gozzi and Fallucchi (2026): emotional framing changed SuperGLUE accuracy by about 4.5 points; joy and apathy beat fear. The effect is small but supports a calm tone over urgency.
- Spangenberger et al. (2026): empathic versus compassionate prompts changed emotional response in learning, not knowledge gain. Empathy should stay calm and bounded.

### Memory

- Kang et al. (MemoryOS, 2025): hierarchical short, mid and long memory improved LoCoMo F1 by 49%. Memory is its own subsystem, not just a longer chat log.
- Mem0 (2026): memory benchmarks measure different things; temporal reasoning, staleness, cross-session identity and privacy remain hard.
- Anokhin et al. (AriGraph, 2024): graph memory beat unstructured history on interactive tasks.
- Shao et al. (2026): an on-device observer agent improved proactive F1 from 0.199 to 0.515 in a week-long study, and users asked for more control over what was learned.
- Chen et al. (2026): AI agent behavioural science argues for measuring behaviour in context rather than only model scores.

## Design decisions carried into V3

1. Default identity is a short behavioural description: calm, direct, warm, plain language, brief acknowledgement before advice, no flattery, clear about uncertainty, no human pretence.
2. The system prompt keeps fixed sections: identity, answer style, judgement and honesty, care, commands, identity anchor. It forbids headings, emoji, filler, restating the question and meta notes such as "Command: none".
3. Claims are tested, not echoed. Vague requests get one short question. Missing facts are named. Estimates use plain hedges such as "probably" or "roughly".
4. Tool and action lines are compact and mandatory when the request needs them. The parser accepts them in the last twenty non-empty lines. The snapshot text includes window IDs and app counts. Calculator output is marked exact and local; workspace text is read-only data.
5. V3 uses a dedicated short prompt for writing actions and asks for output only, with no preamble or notes.
6. Memory stays simple: no hidden long-term profile, no background observation. Multi-turn context is bounded and tested.

The full German notes in `RESEARCH_DE.md` list the source URLs, methods, sample sizes, results and limits for each paper.
