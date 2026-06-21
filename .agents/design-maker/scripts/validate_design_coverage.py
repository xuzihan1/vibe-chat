#!/usr/bin/env python3
"""Validate deterministic structure of Design-Coverage.md."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


REQUIRED = (
    "Design artifact",
    "Design tokens",
    "Approval checkpoints",
    "Components",
    "Page coverage",
    "State coverage",
    "Responsive coverage",
    "Visual QA",
    "Gaps and blockers",
)
PLACEHOLDER = re.compile(r"\bTBD\b|\bTODO\b|\[待补充\]|<待补充>", re.IGNORECASE)
PAGE_ROW = re.compile(
    r"^\|\s*(UI-\d{3,})\s*\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|\s*(Complete|Blocked|Planned)\s*\|$",
    re.MULTILINE,
)
APPROVAL_ROW = re.compile(
    r"^\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|\s*([^|]+)\|\s*(Approved|Rejected|Planned|Awaiting approval|Blocked)\s*\|$",
    re.MULTILINE,
)


def section_body(content: str, title: str) -> str:
    match = re.search(rf"^##\s+{re.escape(title)}\s*$", content, re.MULTILINE)
    if not match:
        return ""
    rest = content[match.end() :]
    next_section = re.search(r"^##\s+", rest, re.MULTILINE)
    return rest[: next_section.start()] if next_section else rest


def validate(path: Path) -> dict[str, object]:
    path = path.resolve()
    errors: list[str] = []
    warnings: list[str] = []
    if not path.is_file():
        return {"valid": False, "path": str(path), "errors": ["file not found"], "warnings": []}

    content = path.read_text(encoding="utf-8")
    if not re.search(r"^#\s+Design Coverage:\s+.+$", content, re.MULTILINE):
        errors.append("missing '# Design Coverage: <name>' title")
    for section in REQUIRED:
        if not re.search(rf"^##\s+{re.escape(section)}\s*$", content, re.MULTILINE):
            errors.append(f"missing required section: {section}")

    placeholders = sorted({m.group(0) for m in PLACEHOLDER.finditer(content)})
    if placeholders:
        errors.append("blocking placeholders found: " + ", ".join(placeholders))

    rows = list(PAGE_ROW.finditer(section_body(content, "Page coverage")))
    if not rows:
        errors.append("Page coverage must contain at least one UI-xxx row")
    page_ids = [row.group(1) for row in rows]
    duplicates = sorted({item for item in page_ids if page_ids.count(item) > 1})
    if duplicates:
        errors.append("duplicate page IDs: " + ", ".join(duplicates))

    report_complete = bool(re.search(r"^-\s*Status\s*:\s*Complete\s*$", content, re.MULTILINE))
    approval_rows = list(APPROVAL_ROW.finditer(section_body(content, "Approval checkpoints")))
    if not approval_rows:
        errors.append("Approval checkpoints must contain at least one checkpoint row")
    if report_complete:
        incomplete = [row.group(1) for row in rows if row.group(5) != "Complete"]
        if incomplete:
            errors.append("Complete report has incomplete page rows: " + ", ".join(incomplete))
        unchecked = re.findall(r"^-\s*\[\s\]\s+(.+)$", content, re.MULTILINE)
        if unchecked:
            errors.append("Complete report has unchecked Visual QA items")
        unapproved = [row.group(1).strip() for row in approval_rows if row.group(5) != "Approved"]
        if unapproved:
            errors.append("Complete report has unapproved checkpoints: " + ", ".join(unapproved))

    for row in rows:
        requirement_ids = row.group(2)
        artifact = row.group(4).strip()
        if not re.search(r"\bFR-\d{3,}\b", requirement_ids):
            warnings.append(f"{row.group(1)} has no FR requirement mapping")
        if artifact in {"-", "N/A", "无"} and row.group(5) == "Complete":
            errors.append(f"{row.group(1)} is Complete without an artifact reference")

    return {
        "valid": not errors,
        "path": str(path),
        "pages": page_ids,
        "approval_checkpoints": [row.group(1).strip() for row in approval_rows],
        "errors": errors,
        "warnings": warnings,
        "note": "Visual quality and artifact existence require rendered inspection.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("coverage_report", type=Path)
    args = parser.parse_args()
    result = validate(args.coverage_report)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
