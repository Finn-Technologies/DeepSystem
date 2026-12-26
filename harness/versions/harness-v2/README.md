# Intermediate V2

Intermediate step between Legacy V1 and New V3. Working state in `finn os` after `fdd3a0c2` with these changes:

- New `harness.cpp` and `harness.hpp`:
  - `systemPrompt()` with a compact role, style, date, action rules and local tool rules. Local tools are offered only for on-device and loopback providers.
  - `parseReply()` with tolerant extraction and strict allowlists for `OPEN:`, `SET:`, `FOCUS:` and `TOOL:`. Unknown IDs are dropped.
  - `cleanThinking()` and `streamPreview()` for reasoning blocks from small models.
  - `recentHistory()` as the shared budgeted history selection.
- `agent.cpp`:
  - CoreAI history capped at 6,000 characters including system prompt and input. API providers keep 10,000.
  - Local tool loop, at most 2 rounds: `TOOL:snapshot` through `finn-mcp` and `TOOL:calc`. Results are transient, capped at 4,000 characters and not saved to history.
  - `FOCUS:<id>` accepts only window IDs from a snapshot and uses the existing window card.
  - Writing actions (`act`, `change`) stay plain text and are never parsed as commands.
- Shared default identity in `src/common/assistant_identity.hpp`.

Files: `agent.cpp`, `agent.hpp`, `harness.cpp`, `harness.hpp`, `assistant_identity.hpp`, `coreai.*`, `desktop.hpp`.
