<p align="center">
  <img src="assets/banner.jpg" alt="NE360X — Xbox 360 Engineering Skill" width="100%" />
</p>

<p align="center">
  <img src="assets/logo.png" alt="NE360X Logo" width="84" height="84" />
</p>

<h1 align="center">NE360X</h1>

An AI agent skill and engineering reference for **Xbox 360 development, PC-to-console porting, packaging, and legitimate homebrew/RGH modding**, grounded in Microsoft XDK 21256.17 (September 2013) and Xbox 360 TCRs v3.4a (December 2014).

## Features

- **PowerPC Xenon & Memory Architecture** — 3-core/6-thread SMT layout, 128-byte cache lines, VMX128 alignment rules, TLB page sizes, OS/Guide reservations, and lockless barriers.
- **Toolchain, XEX & Filesystems** — VC++ 2010 / partial C++0x compatibility, `imagexex.exe` flags, `.xex`/`.xdb`/`.pdb` workflows, `STFS`/`FATX`/`GDFX` filename limits, and mount points.
- **Graphics, Audio, Video & XUI** — ATI Xenos GPU, 10 MB EDRAM & Predicated Tiling, D3D9/HLSL, `XAudio2`/`XACT3`/`XMA2`/`xWMA`, `XMV2`/`XAV`, and `XUI` (`.xui`/`.xur`/`.xzp`, thread-safety traps).
- **Packaging, LIVE, Input & TCRs** — `XLAST` vs Game Configuration Tool vs `BLAST`/`spac.exe`, achievements/DLC/Title Updates, `XNet`/`XHttp`, `XInput2`/Kinect, and TCR v3.4a highlights.
- **Community Modding & Porting Playbook** — Retail vs RGH vs XDK-GB target matrix, 8-step x86-to-Xbox 360 porting checklist, crash/bug diagnostics, and verified `.lib` linking index.
- **Engineering Discipline & Static Audit** — Minimal-change guidelines, provenance tagging, and a read-only Python scanner (`x360_static_audit.py`) for common Xbox 360 porting pitfalls.

## Hardware Architecture Overview

<p align="center">
  <img src="assets/architecture.jpg" alt="Simplified Xbox 360 Xenon CPU and memory diagram" width="100%" />
</p>

*Simplified diagram showing the 3-core Xenon CPU (3.2 GHz), shared 1 MB L2 cache, 512 MB unified GDDR3 memory, and 10 MB EDRAM (accessed via the 500 MHz ATI Xenos GPU with 48 unified shader ALUs).*

## Installation

### Option 1: Agent Skills CLI (Claude Code, Cursor, Codex, etc.)

```bash
npx skills add xrezero-rz/ne360x
```

### Option 2: Claude Code Plugin Marketplace

Inside a Claude Code session:

```text
/plugin marketplace add xrezero-rz/ne360x
/plugin install ne360x@rxtan-rz-skills
```

Or from your shell:

```bash
claude plugin marketplace add xrezero-rz/ne360x
claude plugin install ne360x@rxtan-rz-skills
```

### Option 3: Manual Setup

Copy `skills/ne360x/` into your agent's skills directory (for example `~/.agents/skills/ne360x/` or `.claude/skills/ne360x/`).

## Scripts

```bash
# Scan a C/C++ Xbox 360 port directory for common pitfalls (read-only)
python3 skills/ne360x/scripts/x360_static_audit.py <project_directory>

# Validate SKILL.md, references, and plugin manifests
python3 skills/ne360x/scripts/validate_ne360x.py skills/ne360x
```

## Repository Structure

```text
ne360x/
├── .claude-plugin/
│   ├── marketplace.json
│   └── plugin.json
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.yml
│   │   └── xdk_fact_correction.yml
│   ├── workflows/
│   │   └── validate.yml
│   └── PULL_REQUEST_TEMPLATE.md
├── assets/
│   ├── ASSETS_README.md
│   ├── architecture.jpg
│   ├── banner.jpg
│   └── logo.png
├── skills/
│   └── ne360x/
│       ├── SKILL.md
│       ├── references/
│       │   ├── community-modding-guide.md
│       │   ├── graphics-audio-video-ui.md
│       │   ├── hardware-memory-cpu.md
│       │   ├── packaging-live-input-tcrs.md
│       │   ├── toolchain-xex-filesystems.md
│       │   └── verification-and-ponytail.md
│       └── scripts/
│           ├── validate_ne360x.py
│           └── x360_static_audit.py
├── CHANGELOG.md
├── CLAUDE.md
├── CONTRIBUTING.md
├── LICENSE
├── README.md
└── SECURITY.md
```

## Disclaimer

This repository contains independent technical reference documentation for legitimate homebrew development, porting, diagnostics, preservation, and hardware/OS research. It does **not** include proprietary Microsoft SDK binaries, signing keys, keyvaults, or copyrighted assets, and does not cover piracy, DRM bypassing, or online cheating.

## Contact & Support

- **Issues & Bugs:** [GitHub Issues](https://github.com/xrezero-rz/ne360x/issues)
- **Author:** [RXTan-rz](https://github.com/xrezero-rz)
- **WhatsApp (preferred for faster replies):** [@X_XDZ](https://wa.me/x_xdz)
- **Telegram:** [@X_XZD](https://t.me/X_XZD)

## License

Released under the [GNU Affero General Public License v3.0 (`AGPL-3.0-only`)](LICENSE).

**Commercial licensing:** Organizations wishing to modify or operate NE360X in a closed-source product or network service without complying with AGPLv3 copyleft obligations may contact [@X_XDZ on WhatsApp](https://wa.me/x_xdz) (preferred), [@X_XZD on Telegram](https://t.me/X_XZD), or open an issue on GitHub to arrange a separate commercial license.
