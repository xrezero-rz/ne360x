# Changelog

All notable changes to **NE360X** will be documented in this file.

## [1.0.3] - 2026-12-23

### Changed
- Relicensed NE360X from `MIT` to GNU Affero General Public License v3.0 (`AGPL-3.0-only`) across `LICENSE`, `SKILL.md`, `plugin.json`, and `README.md`.
- Added a commercial-licensing contact note and WhatsApp contact (`@X_XDZ`, preferred for faster replies) alongside Telegram (`@X_XZD`) in `README.md`.

## [1.0.2] - 2026-12-23

### Added
- Prominent reliability note in `SKILL.md` and `references/verification-and-ponytail.md` explicitly permitting either **the user** or **Claude via the control server (MCP)** (after user permission) to read, extract, compress (`.zip`), and upload `xbox360sdk.chm` for higher accuracy and fewer errors.
- Added `"icon": "./assets/logo.png"` to `.claude-plugin/plugin.json` for directory listings and embedded `assets/logo.png` prominently in `README.md`.
- Added brief Arabic trigger phrases to `SKILL.md` `description` to improve automatic activation (without `/` or `@`) for Arabic Xbox 360 queries.

### Changed
- Standardized author/owner identity and marketplace slug (`rxtan-rz-skills`) under `RXTan-rz` across `SKILL.md`, `plugin.json`, `marketplace.json`, `LICENSE`, and `README.md` (existing GitHub repository URLs preserved).

## [1.0.1] - 2026-12-23

### Added
- Permission-gated `xbox360sdk.chm` verification workflow in `SKILL.md` and `references/verification-and-ponytail.md` (read-only external extraction via `hh.exe -decompile` and on-demand local search when MCP is available, plus optional user-provided topic excerpt or `.zip` upload in chat-only sessions, with proprietary-content privacy guidance).

## [1.0.0] - 2026-12-23

### Added
- Unified `ne360x` Agent Skill (`skills/ne360x/SKILL.md`) grounded in XDK 21256.17 (September 2013) and TCR v3.4a (December 2014).
- Six progressive-disclosure reference files covering Xenon CPU/memory/SMT, VC++ 2010/XEX/filesystems, D3D9/XAudio2/XMV2/XUI, XLAST/BLAST/LIVE/TCRs, community RGH porting/diagnostics, and verification/Ponytail discipline.
- Read-only static audit scanner (`scripts/x360_static_audit.py`) and skill/manifest validator (`scripts/validate_ne360x.py`).
- Claude Code plugin and self-hosted marketplace manifests (`.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`).
- GitHub Actions CI validation workflow, issue templates, PR template, MIT License, and English documentation (`README.md`).
- Optimized visual assets in `assets/` (`banner.jpg`, `architecture.jpg`, `logo.png`).
