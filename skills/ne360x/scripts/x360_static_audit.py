#!/usr/bin/env python3
"""Read-only static audit scanner for Xbox 360 (XDK 21256.17) C/C++ ports and assets."""

from __future__ import annotations

import re
import sys
from pathlib import Path

SOURCE_EXTS = {".c", ".cc", ".cpp", ".cxx", ".h", ".hpp", ".hxx", ".inl"}
BUILD_EXTS = {".vcxproj", ".vcproj", ".props", ".bat", ".cmd", ".txt", ".cmake", ".mak"}
SKIP_DIRS = {".git", "build", "Debug", "Release", "node_modules", "__pycache__"}

RULES: list[tuple[str, str, re.Pattern[str], set[str]]] = [
    (
        "ERROR",
        "Debug-only library linked (strip for Retail/RGH)",
        re.compile(
            r"\b(?:xapilibd|d3d9d|d3dx9d|xnetd|xonlined|nuiapid|xaudiod2|xaudio2d|xuirunad|xgraphicsd|xmedia2d|xhv2d|xact3d|xactd3|xbdm)\.lib\b",
            re.IGNORECASE,
        ),
        SOURCE_EXTS | BUILD_EXTS,
    ),
    (
        "ERROR",
        "/AdditionalTitleMemory: is XDK-GB/XDK S only (crashes on 512 MB Retail/RGH)",
        re.compile(r"/AdditionalTitleMemory\s*:", re.IGNORECASE),
        BUILD_EXTS,
    ),
    (
        "ERROR",
        "Desktop-only DirectX 11/12, DirectSound, or WinMM header/lib detected",
        re.compile(
            r"\b(?:d3d11\.h|d3d12\.h|dsound\.h|dxgi\.h|dsound\.lib|winmm\.lib)\b",
            re.IGNORECASE,
        ),
        SOURCE_EXTS | BUILD_EXTS,
    ),
    (
        "ERROR",
        "Removed x86/x64 compiler switch passed to Xenon build",
        re.compile(r"(?:^|\s)/(?:arch:\S+|clr\b|Gd\b|Gr\b|Gz\b|Oy\b|QIfist\b|prefast\b)"),
        BUILD_EXTS,
    ),
    (
        "WARN",
        "Deprecated XDK API/tool (use XAudio2/XACT3/XMedia2/xma2encode/xbpg)",
        re.compile(
            r"\b(?:xaudio\.lib|xact\.lib|xhv\.lib|xmedia\.lib|XMedia\.h|xmaencode\.exe|gc\.exe)\b",
            re.IGNORECASE,
        ),
        SOURCE_EXTS | BUILD_EXTS,
    ),
    (
        "WARN",
        "Fixed-function D3D9 call removed on Xbox 360 (use HLSL shaders)",
        re.compile(r"->\s*(?:SetTransform|SetLight|SetMaterial|SetTextureStageState)\s*\("),
        SOURCE_EXTS,
    ),
    (
        "WARN",
        "Modern C++ feature unsupported or risky on VC++ 2010 XDK front-end",
        re.compile(
            r"\b(?:constexpr|std::thread|std::filesystem|std::optional|std::string_view|std::make_unique|noexcept)\b"
        ),
        SOURCE_EXTS,
    ),
    (
        "WARN",
        "CoInitializeEx called (XAudio2 is a static library on Xbox 360; guard out under _XBOX)",
        re.compile(r"\bCoInitializeEx\s*\("),
        SOURCE_EXTS,
    ),
    (
        "INFO",
        "nullptr used (appears once in XDK 21256.17 help; verify VC++ 2010 build)",
        re.compile(r"\bnullptr\b"),
        SOURCE_EXTS,
    ),
    (
        "WARN",
        "Forward slash inside Xbox device path (use backslash '\\')",
        re.compile(r"""(?:^|["'\s])(?:game|cache0?|hdd|dvd|devkit|usb0):/""", re.IGNORECASE),
        SOURCE_EXTS,
    ),
    (
        "WARN",
        "OutputDebugString call (guard out of Retail builds per TCR #014)",
        re.compile(r"\bOutputDebugString[AW]?\s*\("),
        SOURCE_EXTS,
    ),
    (
        "WARN",
        "Desktop Win32 UI API call (use XUI or XShowMessageBoxUI on Xbox 360)",
        re.compile(r"\b(?:MessageBox[AW]?|CreateWindow(?:Ex)?[AW]?)\s*\("),
        SOURCE_EXTS,
    ),
]


def strip_c_comments(line: str, in_block: bool) -> tuple[str, bool]:
    """Strip C/C++ line and block comments while preserving basic state."""
    out: list[str] = []
    i = 0
    n = len(line)
    while i < n:
        if in_block:
            end = line.find("*/", i)
            if end == -1:
                return "".join(out), True
            in_block = False
            i = end + 2
            continue
        if line[i : i + 2] == "//":
            break
        if line[i : i + 2] == "/*":
            in_block = True
            i += 2
            continue
        out.append(line[i])
        i += 1
    return "".join(out), in_block


def scan(root: Path) -> tuple[int, int, list[str]]:
    findings: list[str] = []
    errors = 0
    warns = 0

    for path in sorted(root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if not path.is_file():
            continue

        rel = path.relative_to(root)
        if len(path.name) > 40 and path.suffix.lower() not in {".md", ".py", ".yml", ".yaml", ".json"}:
            warns += 1
            findings.append(f"[WARN] {rel}: filename exceeds STFS 40-char limit ({len(path.name)} chars)")

        ext = path.suffix.lower()
        if ext not in (SOURCE_EXTS | BUILD_EXTS):
            continue
        try:
            lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
        except OSError:
            continue

        in_block = False
        for lineno, raw_line in enumerate(lines, start=1):
            if ext in SOURCE_EXTS:
                line, in_block = strip_c_comments(raw_line, in_block)
            else:
                line = raw_line
            if not line.strip():
                continue
            for sev, msg, pat, exts in RULES:
                if ext not in exts:
                    continue
                if pat.search(line):
                    if sev == "ERROR":
                        errors += 1
                    elif sev == "WARN":
                        warns += 1
                    findings.append(f"[{sev}] {rel}:{lineno}: {msg}")

    return errors, warns, findings


def main() -> int:
    if len(sys.argv) < 2:
        print("Usage: python3 x360_static_audit.py <project_directory>")
        return 2
    root = Path(sys.argv[1]).resolve()
    if not root.is_dir():
        print(f"Directory not found: {root}")
        return 2

    errors, warns, findings = scan(root)
    if not findings:
        print(f"OK: No common Xbox 360 pitfalls found in {root}")
        return 0

    for f in findings:
        print(f)
    print(f"\nSummary: {errors} error(s), {warns} warning(s), {len(findings)} total finding(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
