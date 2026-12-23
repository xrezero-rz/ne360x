# NE360X Repository Guide

This repository hosts the unified **NE360X** Agent Skill (`skills/ne360x/`).

- Primary skill entrypoint: `skills/ne360x/SKILL.md`
- Validate changes with: `python3 skills/ne360x/scripts/validate_ne360x.py skills/ne360x`
- Keep `.claude-plugin/plugin.json` and `.claude-plugin/marketplace.json` plugin names aligned (`ne360x`), and keep `version` only inside `plugin.json`.
- Ground every Xbox 360 technical claim in verified XDK 21256.17 (Sept 2013) / TCR v3.4a (Dec 2014) docs or tag it clearly as `[Community]` / `[Unverified]`.
- Never commit proprietary Microsoft XDK binaries, keyvaults, or retail signing keys.
