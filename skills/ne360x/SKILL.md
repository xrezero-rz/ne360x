---
name: ne360x
description: Foundational Xbox 360 development, porting, and homebrew modding reference built from XDK 21256.17 (September 2013) and TCR v3.4a (December 2014). Use whenever the user explores, builds, ports, debugs, packages, or modifies anything for Xbox 360 (including RGH/homebrew, XEX executables, imagexex, XLAST, BLAST, spac, SPA achievements, Title Updates, DLC/STFS/FATX/GDFX, PowerPC Xenon CPU, Big-Endian conversion, VMX128, 128-byte cache lines, EDRAM/Predicated Tiling, D3D9/HLSL, XAudio2/XMA2/xWMA, XMV2/XAV, XUI/.xur/.xzp, XNet/XHttp/XAuth, XInput2/Kinect, TCR compliance, or SDK library linking). Also triggers on Arabic requests about اكس بوكس 360، برمجة أو تعديل أو بورت Xbox 360، ملفات XEX وXLAST وRGH.
license: AGPL-3.0-only
metadata:
  author: RXTan-rz
  version: "1.0.3"
---

# ne360x

Foundational reference and operational workflow guide for Xbox 360 development, PC-to-console porting, packaging, debugging, and legitimate homebrew modding, grounded in Microsoft XDK 21256.17 (September 2013) and Xbox 360 TCRs v3.4a (December 2014).

## When to Use

- Exploring Xbox 360 hardware, OS reservations, memory layout, CPU/GPU architecture, or SDK capabilities.
- Building, linking, configuring, or converting executables to `.xex` via `imagexex.exe` and debugging with `.xdb`/`.pdb`.
- Porting x86/PC/Linux games or tools to Big-Endian 64-bit PowerPC (Xenon) and auditing alignment, endianness, or memory.
- Working with Xbox 360 filesystems (`STFS`, `FATX`, `GDFX`), mount points (`game:\`, `cache:\`, `hdd:\`, `dvd:\`, `devkit:\`), USB storage, or `XGD3` discs.
- Creating or troubleshooting `XLAST` (`.xlast`), `BLAST`, `spac.exe`, `SPA` (`.spa.bin` / `spa.h`), achievements, Rich Presence, DLC content packages, or Title Updates.
- Developing graphics (Direct3D 9, EDRAM, Predicated Tiling, HLSL), audio (`XAudio2`, `XACT3`, `XMA2`, `xWMA`), video (`XMV2`, `XAV`), or UI (`XUI`, `.xui`/`.xur`/`.xzp`).
- Integrating networking (`XNet`, `QNet`, `XRNM`, `XHttp`, `XAuth`, `XJSON`), input (`XInput`, `XInput2`, `SmartGlass`), or Kinect (`NUI`).
- Checking TCR compliance, XDK deprecation replacements, or diagnosing crashes and bottlenecks on retail, RGH/homebrew, or dev-kit consoles.

## Core Mental Model: Think Xenon First

Treat Xbox 360 as a fixed, constrained, Big-Endian embedded platform rather than a small Windows PC. Assumptions copied from x86 cause silent stalls, hard crashes, or corrupted assets:

- **CPU:** Custom 64-bit IBM PowerPC (Big-Endian), 3 cores x 2 SMT = 6 hardware threads at 3.2 GHz, 128-byte cache lines, 1 MB shared L2 readable directly by the GPU.
- **Memory:** 512 MB unified GDDR3 on retail consoles (minus 32 MB reserved by the OS/Guide = ~480 MB available). Only dev kits (XDK-GB / XDK S) have extra debug memory.
- **GPU:** 500 MHz ATI Xenos with 48 unified ALUs and **10 MB EDRAM** for render targets, depth-stencil, and MSAA. Surfaces exceeding 10 MB require Predicated Tiling.
- **Core Scheduling:** Core 0 (threads 0-1) has zero OS reservation. Cores 1-2 (threads 2-5) lose 1 ms every 16.67 ms at 60 Hz (1.2 ms at 50 Hz) to the Xbox Guide, dirtying L1 cache each slice.
- **Byte Order:** Multibyte binary structs, file headers, network payloads, and UTF-16 strings authored on PC (Little-Endian) must be byte-swapped for Xenon.

## Reference Routing

Read only the reference file(s) needed for the current task before answering in depth:

| Task Area | Reference File |
| --- | --- |
| CPU, SMT, cache lines, alignment, VMX128, TLB pages, OS reservations, memory copy routines, multithreading | `references/hardware-memory-cpu.md` |
| Compiler (VC++ 2010/C++0x), build/PGO flags, `imagexex.exe`, `.xex`/`.xdb`, filesystems (`STFS`/`FATX`/`GDFX`), paths, dev/debug tools, `XeMID` | `references/toolchain-xex-filesystems.md` |
| Direct3D 9, EDRAM, Predicated Tiling, HLSL, textures, `XAudio2`/`XACT3`/`XMA2`/`xWMA`, `XMV2`/`XAV`, `XUI` (`.xui`/`.xur`/`.xzp`, thread safety) | `references/graphics-audio-video-ui.md` |
| `XLAST` vs Game Configuration Tool vs `BLAST` vs `spac.exe`, achievements/DLC/TU limits, networking/LIVE/HTTPS, input/Kinect, TCR v3.4a summary | `references/packaging-live-input-tcrs.md` |
| Retail vs RGH/homebrew vs XDK-GB rules, PC-to-360 porting checklist, crash/bug diagnostics, full `.lib` linking index | `references/community-modding-guide.md` |
| Minimal-change (Ponytail) discipline, anti-hallucination provenance tags, MCP read-only workflow, manual verification protocol | `references/verification-and-ponytail.md` |

## Helper Scripts

- `scripts/x360_static_audit.py` — Read-only static scanner for C/C++ ports and build files (flags debug-only `.lib` links, `/AdditionalTitleMemory:`, desktop DirectX headers, removed x86 switches, deprecated APIs, forward slashes in Xbox device paths, and `STFS` 40-char filename overflows).
- `scripts/validate_ne360x.py` — Validates `SKILL.md` frontmatter, reference links, and `.claude-plugin/` manifests.

Run with:

```bash
python3 scripts/x360_static_audit.py <project_directory>
python3 scripts/validate_ne360x.py .
```

## First-Run Environment Check (Setup & Dependencies)

Before starting any Xbox 360 build, port, packaging, or debugging task, verify the user's local environment once per workspace:

1. **Check for Xbox 360 XDK & MCP Server**
   - Ask the user (or inspect with explicit permission via MCP, such as Desktop Commander) whether:
     - **Microsoft Xbox 360 SDK (XDK 21256.17)** is installed at `C:\Program Files (x86)\Microsoft Xbox 360 SDK\`.
     - A local **Windows / Desktop MCP server** is configured and connected if automated inspection, file operations, or build commands are requested.
   - Do **not** download or install anything automatically without explicit user approval.

2. **If XDK Is Missing — Provide User-Supplied Placeholders & Open-Source Alternative**
   - Present the following clean placeholders (do not redistribute or link directly to leaked Microsoft installers in this public repository) alongside the open-source toolchain option:
     - **Full SDK/NDK Archive (user-supplied mirror):** `https://opendir.samicrusader.me/XDK/xdk_x360/SDKs%20%2B%20NDKs%20%2B%20XDS%20Extensions/`
     - **XDK 21256.17 Installer (user-supplied mirror):** `https://opendir.samicrusader.me/XDK/xdk_x360/SDKs%20%2B%20NDKs%20%2B%20XDS%20Extensions/XDKSetupXenon21256.17.exe`
     - **Open-Source Alternative (no proprietary XDK required):** `libxenon` (and `XenonRecomp` for static recompilation workflows).
   - Once the user confirms their preferred option and grants explicit approval, guide them step-by-step through setup and installation (or execute the approved installation steps via MCP if the user provides the installer locally and grants permission).

3. **Documentation Extraction (`xbox360sdk.chm`)**
   - Once XDK is available, ask for explicit permission to keep `C:\Program Files (x86)\Microsoft Xbox 360 SDK\` read-only and extract `doc\1033\xbox360sdk.chm` to an external folder (e.g., `C:\xdk_docs_extracted`) using `hh.exe -decompile`.
   - Either the user or Claude (via MCP) may perform the extraction, zipping, and upload/reading of the extracted docs. Keep proprietary Microsoft documentation private and delete temporary copies afterward if the user requests.

## Core Workflows

### 1. Answer Technical Questions and Verify Targets

1. Confirm which target environment applies: **Retail / RGH / homebrew** (512 MB, no debug libs, no extra memory), **Standard XDK** (512 MB + debug hardware), or **XDK-GB / XDK S** (extra debug memory). Never recommend dev-kit-only options such as `/AdditionalTitleMemory:` or `xnetd.lib`/`xonlined.lib`/`xapilibd.lib` for retail or RGH builds.
2. Load the matching reference file(s) from the table above to pull exact library names, flags, limits, and deprecated-vs-current replacements.
3. Explicitly mark what comes from official XDK 21256.17 documentation versus general community homebrew practice (for example, RGH loaders, Aurora/DashLaunch, or unofficial repack tools). Follow the provenance rules in `references/verification-and-ponytail.md` and never fabricate undocumented executable names or file paths.
4. **Important reliability note:** Whenever an API signature, compiler flag, struct, `.xlast` rule, or TCR edge case is not confirmed in `references/*.md`, explicitly ask the user for permission to read, extract (`hh.exe -decompile` outside the SDK folder), compress (`.zip`), and/or upload `doc\1033\xbox360sdk.chm` and needed SDK headers to the chat — performed either by **the user** or by **Claude via the control server (MCP)** — to maximize accuracy, understanding, and avoid errors. Follow the exact protocol and privacy notice in `references/verification-and-ponytail.md`.

### 2. Build and Package an Executable or Mod

1. Compile with the matching XDK release across compiler, linker, CRT, and every linked `.lib` (TCR #008). Mixing SDK versions causes subtle crashes and fails certification.
2. Convert the linked PE `.exe` into `.xex` with `imagexex.exe`, explicitly setting `/TITLEID:`, `/OUT:`, `/format:{raw|compressed}`, and `/lankey:` if LAN/System Link is needed.
3. Keep release/profiling builds separate from debug builds; never profile unoptimized Debug builds, and strip `OutputDebugString` from final retail builds (TCR #014).
4. For achievements, Rich Presence, stats, DLC, or Title Updates in offline/local/homebrew projects, default to **XLAST** (`.xlast`) and automate with **BLAST** (or `spac.exe` if present in the user's toolchain). Use the Xbox LIVE Game Configuration Tool only for licensed GDN/PartnerNet workflows.

### 3. Port Code or Assets from PC / x86 to Xbox 360

Follow the 8-step porting checklist in `references/community-modding-guide.md`, and run `scripts/x360_static_audit.py` on the project tree as a read-only pre-flight check:

1. Audit endianness across every binary format, network packet, and wide string.
2. Audit alignment (16-byte for VMX128; avoid misaligned integers crossing 32-byte boundaries).
3. Cap runtime memory to ~480 MB and plan EDRAM allocation/Predicated Tiling for 720p+ render targets and MSAA.
4. Pin latency-critical loops to Core 0 (threads 0-1) because Cores 1-2 lose periodic Guide time slices.
5. Verify C++ syntax compatibility against VC++ 2010 front-end (partial C++0x only).
6. Normalize paths to backslashes (`\`) and device roots (`game:\`, `cache:\`, `hdd:\`, `dvd:\`, `usb0:\`), enforcing `STFS` 40-char filename limits.
7. Convert assets to Xenon-native formats (tiled DDS/textures, `XMA2` or `xWMA` audio, WMV9 for `XMV2` video, `.xur`/`.xzp`/`.xus` for `XUI`).
8. Validate packaging, test in Release configuration on target 512 MB hardware, and run through the diagnostic checklist in `references/community-modding-guide.md`.

### 4. Stay Within Legitimate Scope

Focus on homebrew development, SDK documentation, ports, translations, asset pipelines, debugging, preservation, and hardware/OS understanding. Decline workflows aimed at piracy, stealing keyvaults or retail signing keys, bypassing online DRM, or multiplayer cheating; pivot cleanly to legitimate homebrew/RGH/dev-kit alternatives.

## Gotchas

- **Deprecated APIs:** Prefer `XAudio2` over `XAudio`/`DirectSound`, `XACT3` over `XACT`, `xma2encode.exe` over `xmaencode.exe`, `XMV2` (`xmedia2.lib`) for offline video over `XAV` (online + PlayReady DRM), `xbpg.exe` over `gc.exe`, and currency Marketplace enumerators over Points enumerators (Sept 2013 XDK).
- **Name collisions:** `gc.exe` in XDK 21256.17 is the deprecated Kinect Grammar Compiler, NOT the Game Configuration Tool. The GUI executable filename for `Xbox LIVE Game Configuration Tool` (inside the separate `Xbox LIVE Publishing Toolkit`) is not documented in XDK 21256.17 help.
- **XMA2 preview trap:** `XMA2` uses the Xbox 360 hardware decoder and cannot be auditioned on Windows. Test `XMA2` audio on the console.
- **XUI threading crash:** Most XUI APIs and the message framework are not thread-safe. Never call functions like `XuiElementSetPosition` from multiple threads concurrently; load scenes in the background using Suspended State (`XuiSceneCreateEx`, `XuiElementSuspend`).
- **XLAST traps:** Never place multiple `.xlast` projects in one folder; restrict node names to alphanumeric + `_` (spaces/dashes fail only at build time); keep filenames <= 40 chars; recreate Rich Presence strings containing Float/LongFloat values to force updates.
- **HTTPS lockdown:** `XHttp` on Xbox 360 cannot connect to arbitrary public HTTPS domains like a desktop browser; endpoints must be pre-configured for the title.
- **Filename length mismatch:** `STFS` allows 40 chars, `FATX` allows 42 chars, and `GDFX` (DVD) allows 255 chars. Design for 40 chars whenever files may enter a content package.
- **C++11 expectations:** The XDK 21256.17 compiler uses the Visual C++ 2010 front-end (partial C++0x: lambdas, rvalue references, `static_assert`, `auto`). Modern C++11/14/17/20 code needs backporting; even `nullptr` appears only once in the entire 11,911-page help archive.
- **Source hygiene:** Keep the exact version tag (`21256.17` / Sept 2013; TCRs `v3.4a` / Dec 2014) clear when citing SDK rules, and remind users that Xbox 360 LIVE/GDN submission endpoints from 2013 are historical.
