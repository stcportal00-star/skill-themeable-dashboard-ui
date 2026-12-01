# Security notes for this skill

Skills are instructions plus scripts that an AI agent may run on your machine, so read them before installing any skill, including this one. A Snyk article on UI/UX skills ([source](https://snyk.io/articles/top-claude-skills-ui-ux-engineers/)) reports research that a share of public skills contain prompt injection or other flaws; the figures it cites were not verified here. Treat that as a reason to check, not as a measurement.

## What this skill's scripts do (verified by reading them and by a text search)
- `theme.py`, `render.py`, `scaffold.py`, `design_system.py`: compute colours and text, and write files **only** to the folder you pass with `--out`. `scaffold.py` copies files from this skill's `recipes/` folder.
- `audit.py`, `audit_rules.py`: read files under the path you pass, print findings, and write a JSON file only if you pass `--json`.
- No script opens a network connection, runs a shell command, evaluates code, or reads outside the paths you give it. Check yourself: `grep -nE "socket|urllib|requests|subprocess|eval\(|exec\(|os\.system" skills/themeable-dashboard-ui/scripts/*.py` returns nothing.
- The browser page (`docs/`) computes everything in your browser and sends nothing anywhere; there are no external scripts, fonts or trackers.
- The skill declares no `allowed-tools` and asks for no special permission; your agent's normal permission prompts apply.

## Pinning
The audit's rule set is pinned: `python scripts/audit.py --rules` prints the SHA-256 of `audit_rules.py`, and saved audit results carry it, so a changed rule set is visible in a before/after comparison. The test `tests/parity.test.mjs` makes the Python and JavaScript engines agree on every format byte for byte.

## Before you trust generated code
Generated and recipe code for Swift, Kotlin, Dart, TypeScript (React, React Native, MUI), Vue and Svelte is **text that has not been compiled by the author**. Build it in your project, run the framework's linter and an accessibility pass, and read it.

## Reporting
Open a GitHub issue; never include real people's data or secrets.
