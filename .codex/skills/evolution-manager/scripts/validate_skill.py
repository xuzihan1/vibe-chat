#!/usr/bin/env python3
"""Validate a Skill's deterministic structure and record prompt-guide evidence."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FRONTMATTER_PATTERN = re.compile(r"^---\r?\n(.*?)\r?\n---\r?\n", re.DOTALL)


def parse_frontmatter(content: str) -> tuple[dict[str, str], list[str]]:
    match = FRONTMATTER_PATTERN.match(content)
    if not match:
        return {}, ["SKILL.md must start with valid YAML frontmatter"]

    values: dict[str, str] = {}
    errors: list[str] = []
    for raw_line in match.group(1).splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if ":" not in line:
            errors.append(f"unsupported frontmatter line: {raw_line}")
            continue
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key in values:
            errors.append(f"duplicate frontmatter key: {key}")
        values[key] = value
    return values, errors


def extract_yaml_value(content: str, key: str) -> str | None:
    pattern = re.compile(rf"^\s*{re.escape(key)}:\s*[\"']?(.*?)[\"']?\s*$", re.MULTILINE)
    match = pattern.search(content)
    return match.group(1).rstrip("\"'") if match else None


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def validate(skill_dir: Path, prompt_guide: Path | None) -> dict[str, object]:
    errors: list[str] = []
    warnings: list[str] = []
    evidence: dict[str, str] = {}

    skill_dir = skill_dir.resolve()
    skill_md = skill_dir / "SKILL.md"
    openai_yaml = skill_dir / "agents" / "openai.yaml"

    if not skill_md.is_file():
        errors.append("SKILL.md not found")
        content = ""
        frontmatter: dict[str, str] = {}
    else:
        content = skill_md.read_text(encoding="utf-8")
        frontmatter, frontmatter_errors = parse_frontmatter(content)
        errors.extend(frontmatter_errors)

    allowed_keys = {"name", "description"}
    unexpected = sorted(set(frontmatter) - allowed_keys)
    if unexpected:
        errors.append(f"unexpected frontmatter keys: {', '.join(unexpected)}")

    name = frontmatter.get("name", "")
    description = frontmatter.get("description", "")
    if not name:
        errors.append("frontmatter name is required")
    elif not NAME_PATTERN.fullmatch(name):
        errors.append("name must be kebab-case")
    elif len(name) > 64:
        errors.append("name must be at most 64 characters")
    elif skill_dir.name != name:
        errors.append(f"directory name '{skill_dir.name}' must match skill name '{name}'")

    if not description:
        errors.append("frontmatter description is required")
    elif len(description) > 1024:
        errors.append("description must be at most 1024 characters")

    if content:
        if len(content.splitlines()) > 500:
            errors.append("SKILL.md must stay under 500 lines")
        if re.search(r"\[TODO|TODO:\s", content, re.IGNORECASE):
            errors.append("SKILL.md contains TODO placeholders")

    if not openai_yaml.is_file():
        errors.append("agents/openai.yaml not found")
    else:
        yaml_content = openai_yaml.read_text(encoding="utf-8")
        display_name = extract_yaml_value(yaml_content, "display_name")
        short_description = extract_yaml_value(yaml_content, "short_description")
        default_prompt = extract_yaml_value(yaml_content, "default_prompt")
        if not display_name:
            errors.append("openai.yaml display_name is required")
        if not short_description or not 25 <= len(short_description) <= 64:
            errors.append("openai.yaml short_description must be 25-64 characters")
        if not default_prompt:
            errors.append("openai.yaml default_prompt is required")
        elif name and f"${name}" not in default_prompt:
            errors.append(f"openai.yaml default_prompt must mention ${name}")

    if prompt_guide is None:
        warnings.append("prompt guide evidence not recorded; pass --prompt-guide")
    else:
        prompt_guide = prompt_guide.resolve()
        if not prompt_guide.is_file():
            errors.append(f"prompt guide not found: {prompt_guide}")
        else:
            stat = prompt_guide.stat()
            evidence = {
                "path": str(prompt_guide),
                "sha256": sha256(prompt_guide),
                "modified_utc": datetime.fromtimestamp(
                    stat.st_mtime, tz=timezone.utc
                ).isoformat(),
            }

    return {
        "valid": not errors,
        "skill_dir": str(skill_dir),
        "errors": errors,
        "warnings": warnings,
        "prompt_guide": evidence,
        "note": "GPT-5.5 semantic compliance requires the manual review in SKILL.md.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_dir", type=Path)
    parser.add_argument("--prompt-guide", type=Path)
    args = parser.parse_args()

    result = validate(args.skill_dir, args.prompt_guide)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
