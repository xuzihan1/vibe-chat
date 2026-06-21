#!/usr/bin/env python3
"""Validate deterministic parts of a Product-Spec.md document."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


REQUIRED_SECTIONS = (
    "Grilling 状态",
    "已确认意图",
    "问题与当前替代",
    "用户与核心工作",
    "成功标准",
    "第一版范围",
    "用户路径",
    "功能需求",
    "领域语言与数据",
    "非功能需求",
    "产品权限边界",
    "假设与验证",
    "验收追踪",
)

REQUIREMENT_HEADING = re.compile(
    r"^###\s+((?:FR|NFR|AI)-\d{3,})\s+[—-]\s+(.+?)\s*$", re.MULTILINE
)
FUNCTION_HEADING = re.compile(r"^###\s+(FR-\d{3,})\s+[—-]\s+.+?$", re.MULTILINE)
BLOCKING_PLACEHOLDER = re.compile(
    r"\bTBD\b|\bTODO\b|\[待补充\]|<待补充>|待定(?!时点)", re.IGNORECASE
)
FR_FIELDS = ("触发", "系统行为", "结果", "失败/边界", "验收")
UNRESOLVED_GRILLING_STATES = ("未探索", "讨论中", "待确认")


def section_exists(content: str, title: str) -> bool:
    return bool(re.search(rf"^##\s+{re.escape(title)}\s*$", content, re.MULTILINE))


def function_blocks(content: str) -> list[tuple[str, str]]:
    matches = list(FUNCTION_HEADING.finditer(content))
    blocks: list[tuple[str, str]] = []
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(content)
        next_h2 = re.search(r"^##\s+", content[match.end() : end], re.MULTILINE)
        if next_h2:
            end = match.end() + next_h2.start()
        blocks.append((match.group(1), content[match.end() : end]))
    return blocks


def validate(path: Path) -> dict[str, object]:
    errors: list[str] = []
    warnings: list[str] = []
    path = path.resolve()

    if not path.is_file():
        return {"valid": False, "path": str(path), "errors": ["file not found"], "warnings": []}

    content = path.read_text(encoding="utf-8")
    if not re.search(r"^#\s+Product Spec:\s+.+$", content, re.MULTILINE):
        errors.append("missing '# Product Spec: <name>' title")

    for section in REQUIRED_SECTIONS:
        if not section_exists(content, section):
            errors.append(f"missing required section: {section}")

    placeholders = sorted(set(match.group(0) for match in BLOCKING_PLACEHOLDER.finditer(content)))
    if placeholders:
        errors.append(f"blocking placeholders found: {', '.join(placeholders)}")

    requirements = [match.group(1) for match in REQUIREMENT_HEADING.finditer(content)]
    if not any(item.startswith("FR-") for item in requirements):
        errors.append("at least one FR requirement is required")

    duplicates = sorted({item for item in requirements if requirements.count(item) > 1})
    if duplicates:
        errors.append(f"duplicate requirement IDs: {', '.join(duplicates)}")

    for requirement_id, block in function_blocks(content):
        missing_fields = [
            field
            for field in FR_FIELDS
            if not re.search(rf"\*\*{re.escape(field)}\*\*\s*[:：]", block)
        ]
        if missing_fields:
            errors.append(f"{requirement_id} missing fields: {', '.join(missing_fields)}")

    if "明确不做" not in content and "Out of scope" not in content:
        errors.append("first-version scope must include an explicit not-doing list")

    confirmed = bool(re.search(r"^-\s*Status\s*:\s*Confirmed\s*$", content, re.MULTILINE))
    if confirmed:
        unresolved = [state for state in UNRESOLVED_GRILLING_STATES if state in content]
        if unresolved:
            errors.append(
                "Confirmed spec contains unresolved grilling states: " + ", ".join(unresolved)
            )

    if not re.search(r"Outcome\s*[:：]", content):
        warnings.append("confirmed intent does not use an explicit Outcome field")
    if not re.search(r"User\s*[:：]", content):
        warnings.append("confirmed intent does not use an explicit User field")

    return {
        "valid": not errors,
        "path": str(path),
        "requirements": requirements,
        "errors": errors,
        "warnings": warnings,
        "note": "Product value, intent confirmation, and requirement correctness still require semantic review.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("product_spec", type=Path)
    args = parser.parse_args()
    result = validate(args.product_spec)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
