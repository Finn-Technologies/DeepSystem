# Legacy V1 harness

Source: commit `fdd3a0c2` in `finn os` (`apps/deepsystem`), before the harness rework.

- System prompt: `You are {name}. {personality}` plus lists for `OPEN:` and `SET:`.
- Default personality: `Thoughtful, practical and concise.`
- History: up to 10,000 characters, completed chat pairs only.
- Reply parsing: exact last line `OPEN:<id>` or `SET:<pref>`. No tolerance for spacing, case or trailing text.
- No reasoning filter, no tool loop, no `FOCUS:`, no local context budget.

Files: `agent.cpp`, `agent.hpp`, `coreai.*`, `desktop.hpp`.
