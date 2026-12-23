#!/usr/bin/env python3
"""Validate the NE360X Agent Skill and Claude Plugin repository layout."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ALLOWED_KEYS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
REF_RE = re.compile(r"`((?:references|scripts|assets)/[A-Za-z0-9_.\-/]+)`")


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("SKILL.md must start with YAML frontmatter delimiter '---'.")
    end = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end = idx
            break
    if end is None:
        raise ValueError("Missing closing YAML frontmatter delimiter '---'.")

    fm: dict[str, str] = {}
    current_key: str | None = None
    for line in lines[1:end]:
        if not line.strip():
            continue
        if line[0].isspace():
            if current_key:
                fm[current_key] += "\n" + line.strip()
            continue
        if ":" not in line:
            raise ValueError(f"Malformed frontmatter line: {line}")
        key, val = line.split(":", 1)
        current_key = key.strip()
        fm[current_key] = val.strip().strip('"').strip("'")

    body = "\n".join(lines[end + 1 :]).strip()
    return fm, body


def validate_skill(skill_dir: Path) -> list[str]:
    errors: list[str] = []
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return [f"Missing SKILL.md in {skill_dir}"]

    text = skill_md.read_text(encoding="utf-8")
    try:
        fm, body = parse_frontmatter(text)
    except ValueError as exc:
        return [str(exc)]

    extra_keys = set(fm.keys()) - ALLOWED_KEYS
    if extra_keys:
        errors.append(f"Unexpected frontmatter key(s): {sorted(extra_keys)}")

    name = fm.get("name", "")
    if not (1 <= len(name) <= 64) or not NAME_RE.match(name):
        errors.append(f"Invalid skill name '{name}'. Must match {NAME_RE.pattern} (1-64 chars).")
    if name != skill_dir.name:
        errors.append(f"Skill name '{name}' must match folder name '{skill_dir.name}'.")

    desc = fm.get("description", "")
    if not (1 <= len(desc) <= 1024):
        errors.append(f"Description length must be 1-1024 chars (got {len(desc)}).")

    compat = fm.get("compatibility", "")
    if compat and len(compat) > 500:
        errors.append(f"Compatibility length must be <= 500 chars (got {len(compat)}).")

    body_lines = len(body.splitlines())
    if body_lines > 500:
        errors.append(f"SKILL.md body exceeds 500 lines ({body_lines} lines).")

    referenced = set(REF_RE.findall(body))
    for ref_path in sorted(referenced):
        if not (skill_dir / ref_path).is_file():
            errors.append(f"Referenced file missing: {ref_path}")

    refs_dir = skill_dir / "references"
    if refs_dir.is_dir():
        for md in sorted(refs_dir.glob("*.md")):
            rel_md = f"references/{md.name}"
            if rel_md not in referenced:
                errors.append(f"Unreferenced file in SKILL.md: {rel_md}")

    return errors


def validate_plugin_manifests(repo_root: Path) -> list[str]:
    errors: list[str] = []
    plugin_json = repo_root / ".claude-plugin" / "plugin.json"
    market_json = repo_root / ".claude-plugin" / "marketplace.json"
    if not plugin_json.is_file() and not market_json.is_file():
        return errors

    plugin_data = None
    if plugin_json.is_file():
        try:
            plugin_data = json.loads(plugin_json.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {plugin_json}: {exc}")
        else:
            if not plugin_data.get("name"):
                errors.append("plugin.json missing required 'name'.")

    if market_json.is_file():
        try:
            market_data = json.loads(market_json.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"Invalid JSON in {market_json}: {exc}")
        else:
            for req in ("name", "owner", "plugins"):
                if req not in market_data:
                    errors.append(f"marketplace.json missing required '{req}'.")
            for entry in market_data.get("plugins", []):
                if not entry.get("name") or not entry.get("source"):
                    errors.append("marketplace.json plugin entry missing 'name' or 'source'.")
                if plugin_data and entry.get("name") != plugin_data.get("name"):
                    errors.append("marketplace entry name does not match plugin.json name.")
                if "version" in entry and plugin_data and "version" in plugin_data:
                    errors.append("Do not duplicate 'version' in both plugin.json and marketplace.json entry.")
    return errors


def main() -> int:
    target = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    errors = validate_skill(target)
    repo_root = target.parent.parent if target.parent.name == "skills" else target.parent
    errors.extend(validate_plugin_manifests(repo_root))
    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print(f"  - {e}")
        return 1
    print(f"OK: {target} passed all NE360X checks.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
