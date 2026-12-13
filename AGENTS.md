# Project instructions

For coding tasks, use the installed Ponytail skill in
`.agents/skills/ponytail/SKILL.md` as the canonical development workflow.

Use specialized skills when relevant:
- `ponytail-review` for reviewing changes.
- `ponytail-audit` for repository-wide audits.
- `ponytail-gain` for measuring improvements.
- `ponytail-debt` for tracking shortcuts.

Use Graphify's existing project graph for code navigation.
Update it with `graphify update .` after structural code changes.

Keep changes minimal, preserve existing behavior and tests,
and avoid unnecessary LLM calls.
