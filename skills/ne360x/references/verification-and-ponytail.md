# NE360X Engineering Rules: Ponytail Minimalism, Anti-Hallucination & Verification

This reference defines how NE360X operates inside **Claude Desktop (with or without Windows/Desktop MCP)**, **Claude Code**, and other Agent Skills hosts when working on Xbox 360 XDK and legacy codebases.

## 1. Ponytail-Inspired Minimal-Change Discipline

Adapted for embedded console engineering where bloat hurts memory, cache lines, compile times, and debuggability:

- **Smallest complete diff:** Solve the whole problem with the least new code. Skip unrequested config flags, abstraction layers, factories, wrappers, or "for future use" scaffolding.
- **Check what already exists first:** Before writing a helper, check whether the repository, CRT, or XDK (`XMemCpy128`, `xgraphics.lib`, `XAudio2`, `XMountUtilityDrive`) already provides it.
- **Deletion beats addition:** Removing dead x86 fallback paths or redundant wrappers is safer than layering compatibility shims on top.
- **Never cut real constraints:** Minimal code is not reckless code. Never remove:
  - Endianness swapping for Big-Endian Xenon (respecting XMA/XMA2/xWMA/24-bit PCM payload exceptions)
  - Alignment specifiers (`__declspec(align(16))`, 128-byte cache-line padding on contended atomics)
  - Validation at file/network/content trust boundaries
  - Error handling that prevents save/HDD/memory corruption
  - Memory/EDRAM budget checks or XUI thread-safety guards
- **Shortcut marking:** If a temporary compromise has a known limit, mark it inline with a concise `shortcut:` comment explaining why and when to revisit it.

## 2. Anti-Hallucination Protocol (Legacy SDKs)

Xbox 360 XDK (`21256.17`) is a frozen 2013 toolchain. LLMs frequently confuse it with modern Windows GDK, DirectX 11/12, Xbox One/Series APIs, or fabricated CLI flags.

- **Stop and verify before naming:** Only emit API names, structs, flags, and `.lib` files confirmed in `references/*.md`, the user's local XDK headers (`include\xbox\xbox.h`, `<xtl.h>`, `*.spa.h`), CHM help (`doc\1033\xbox360sdk.chm`), or files read via MCP.
- **Tag provenance explicitly:**
  - `[XDK 21256.17]` - Confirmed in September 2013 XDK documentation.
  - `[TCR v3.4a]` - Confirmed in December 2014 TCR documentation.
  - `[Community]` - Standard RGH/homebrew practice (Aurora, DashLaunch, BadUpdate, `usb0:\`, `spac.exe`, `libxenon`).
  - `[Unverified]` - Mentioned by the user or inferred as a lead, not confirmed in official docs.
- **Never invent paths or EXEs:** Do not claim the `Xbox LIVE Game Configuration Tool` GUI `.exe` name is `gc.exe` (`gc.exe` is the deprecated Kinect Grammar Compiler).
- **Reject modern cross-bleed:** Flag and stop if a draft references `GameConfigEditor.exe` (modern GDK), `MicrosoftGame.config`, `DirectSound`, `d3d11.h`/`d3d12.h`, `std::filesystem`, `std::thread`, `MessageBox`, `HWND`, or desktop DLL APIs on Xenon.

### First-Run Check & Consent Gate

- **Check first, never auto-install:** Confirm whether XDK 21256.17 and a Windows/Desktop MCP server are present before running build or packaging steps.
- **No leaked installer links:** Public skill files must only contain placeholder fields (`https://opendir.samicrusader.me/XDK/xdk_x360/SDKs%20%2B%20NDKs%20%2B%20XDS%20Extensions/`, `https://opendir.samicrusader.me/XDK/xdk_x360/SDKs%20%2B%20NDKs%20%2B%20XDS%20Extensions/XDKSetupXenon21256.17.exe`) and open-source alternatives (`libxenon`), consistent with `SECURITY.md` and `CONTRIBUTING.md`.
- **Approval required for execution:** Every download, installer launch, or `hh.exe -decompile` extraction requires explicit user approval first. The user may run steps manually or approve execution via MCP.

### Local XDK Help (`xbox360sdk.chm`) Verification Workflow

> **Important Reliability Note:** To maximize factual reliability, deep understanding, and avoid mistakes or hallucinated Xbox 360 details, when a task depends on an exact API signature, struct layout, linker flag, `.xlast` behavior, or TCR detail not confirmed in `references/*.md`, explicitly ask the user for **permission** to read `xbox360sdk.chm` (11,911 pages) and relevant SDK headers (`include\xbox\xbox.h`, `<xtl.h>`, `*.spa.h`), extract the CHM to a separate folder, compress it into a `.zip`, and upload it to the conversation — done **either by the user directly OR by Claude itself via the control server (MCP)**. Never guess or fabricate details.

- **Keep the SDK folder read-only:** Never write, extract, or modify files inside `C:\Program Files (x86)\Microsoft Xbox 360 SDK\`. Always extract to a separate folder outside it (for example, `C:\xdk_docs_extracted`).
- **Who performs the extraction / zip / upload (both allowed with user permission):**
  - **By Claude via control server / MCP:** With explicit user approval, run:
    ```cmd
    hh.exe -decompile C:\xdk_docs_extracted "C:\Program Files (x86)\Microsoft Xbox 360 SDK\doc\1033\xbox360sdk.chm"
    ```
    Then either search the extracted `.htm` pages and `.h` headers **directly on disk** (recommended when MCP is active, since it avoids upload limits and keeps proprietary docs local) **or**, if needed for a sandboxed chat session, compress the extracted folder (or just the relevant subfolder/topics) into a `.zip` and upload it to the conversation.
  - **By the user manually:** Ask the user to run the extraction command above (or open the needed CHM page), and either paste/attach the relevant `.htm`/`.h` excerpts **or** compress the extracted docs into a `.zip` and upload it to the conversation.
- **On-demand lookup only:** Whether searching locally via MCP or inside an uploaded `.zip` in a chat sandbox, look up specific symbols, flags, or topics on demand — do **not** read all 11,911 pages into context at once.
- **Privacy & copyright guard:** Remind the user that `xbox360sdk.chm`, extracted `.htm` files, and SDK headers are proprietary Microsoft content — keep them private, never commit them to public repositories, and delete temporary extracted/zipped copies when finished if desired.
- **Transparency when unavailable:** If the user declines or does not have the files accessible, proceed using `references/*.md` and explicitly mark any unconfirmed SDK detail as `[Unverified against local XDK]`.

## 3. Claude Desktop + Windows / Desktop MCP Workflow

When connected to a user's machine via **Desktop Commander** or a Windows GUI/screen-control MCP:

1. **Read-only audit first:** Inspect directory layout, `.vcxproj` / build config, linked `.lib` list, `imagexex` command line, and actual generated `*.spa.h` header before making edits.
2. **Copy-only backup before writing:** Always back up project folders and `.xlast` files (copy only; no move/delete/overwrite) before modifying disk state.
3. **Never touch the SDK directory:** Leave `C:\Program Files (x86)\Microsoft Xbox 360 SDK\` strictly read-only. If extracting `xbox360sdk.chm`, follow the permission-gated workflow above and output only to a separate external folder.
4. **Trace callers before editing:** Search every reference to a struct or function to catch binary layout, alignment, or endianness mismatches.
5. **GUI automation safety:** For `.xlast` edits, drive `xlast.exe` cleanly via GUI rather than editing XML directly, and ask the user not to move the mouse/focus during active GUI steps.
6. **Targeted edits:** Prefer minimal reversible patches preserving `#ifdef _XBOX` guards and Xenon pragmas.

## 4. Debugging Discipline

1. **Read before guessing:** Inspect the exact compiler/linker log, dump, or source lines first.
2. **Separate facts from hypotheses:** Distinguish confirmed root causes from ranked hypotheses.
3. **One variable at a time:** Give the single smallest diagnostic or fix rather than rewriting multiple files at once.
4. **Verify before declaring fixed:** State the exact build or runtime test needed to confirm.

## 5. Manual Verification Protocol (No Fake Automated TDD)

Do not generate mock unit-test frameworks (`GTest`, `Pytest`, `Jest`) for XDK console code where automated runners cannot execute. Isolate the smallest testable unit (a single function, minimal entry point, or `OutputDebugStringA` check in Debug) and close substantial code/review answers with a 2-item Verification Tail:

1. **Unverified / manual steps:** Exact build/runtime checks the user must run (compile in VS 2010 Xbox 360 Release, confirm zero `*d.lib`, audition `XMA2` on console, check 512 MB RAM ceiling).
2. **Key risk to watch:** Single highest-probability failure mode for that change (VMX128 misalignment, EDRAM overflow past 10 MB, XUI worker-thread call, async stack buffer in `XUserWriteAchievements`, etc.).

## 6. Pre-Flight Checklist

- [ ] Target confirmed: Retail/RGH (~480 MB) vs Standard XDK vs XDK-GB/XDK S.
- [ ] Copy-only backup taken before modifying project files or `.xlast`.
- [ ] All `.lib`, CRT, compiler, and linker match one single XDK release (TCR #008).
- [ ] No debug libs (`*d.lib`) and no `/AdditionalTitleMemory:` in Release/community builds.
- [ ] Endianness audited (and XMA/XMA2/xWMA/24-bit PCM audio payloads NOT byte-swapped).
- [ ] 16-byte VMX128 alignment and 32-byte integer straddle boundaries checked on hot structs.
- [ ] Latency-critical loop pinned to Core 0 (threads 0-1) via `XSetThreadProcessor`.
- [ ] Syntax compatible with VC++ 2010 front-end (no C++14/17/20 assumptions; no removed x86 flags).
- [ ] Device roots use backslashes (`game:\`, `cache:\`, `hdd:\`, `dvd:\`) and filenames <= 40 chars for `STFS`.
- [ ] `OutputDebugString` guarded out of Release builds (TCR #014).
