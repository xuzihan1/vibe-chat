#!/usr/bin/env python3
"""Validate the structural contract of an ARCHITECTURE.md document."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


REQUIRED_HEADINGS = (
    "Architecture goal and scope",
    "Context and constraints",
    "System context",
    "Module map",
    "Dependency rules",
    "Data ownership",
    "Critical flows",
    "Interfaces and contracts",
    "Trust, security, and privacy",
    "Architecture decisions",
    "Risks and validation",
    "Requirement traceability",
)

PLACEHOLDER_PATTERNS = (
    r"\bTODO\b",
    r"\bTBD\b",
    r"\bFIXME\b",
    r"待补充",
    r"待完善",
    r"稍后决定",
    r"handle errors appropriately",
)

ID_KINDS = {
    "module": r"\bMOD-\d{3}\b",
    "flow": r"\bFLOW-\d{3}\b",
    "interface": r"\bIF-\d{3}\b",
    "requirement": r"\b(?:FR|NFR|AI)-\d{3}\b",
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate required architecture sections, IDs, and status rules."
    )
    parser.add_argument("document", type=Path, help="Path to ARCHITECTURE.md")
    return parser.parse_args()


def section_body(text: str, heading: str) -> str | None:
    pattern = re.compile(
        rf"^##\s+{re.escape(heading)}\s*$\n(?P<body>.*?)(?=^##\s+|\Z)",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    )
    match = pattern.search(text)
    return match.group("body").strip() if match else None


def validate(path: Path) -> dict[str, object]:
    errors: list[str] = []
    warnings: list[str] = []

    if not path.is_file():
        return {"valid": False, "errors": [f"Document not found: {path}"], "warnings": []}

    text = path.read_text(encoding="utf-8-sig")
    if not re.search(r"^#\s+Architecture:\s+\S", text, re.MULTILINE):
        errors.append("Title must use '# Architecture: <project name>'.")

    status_match = re.search(r"^Status:\s*(Draft|Confirmed)\s*$", text, re.MULTILINE)
    if not status_match:
        errors.append("Document must declare 'Status: Draft' or 'Status: Confirmed'.")

    for heading in REQUIRED_HEADINGS:
        body = section_body(text, heading)
        if body is None:
            errors.append(f"Missing required heading: ## {heading}")
        elif len(re.sub(r"\s+", "", body)) < 20:
            errors.append(f"Section is too thin to be actionable: ## {heading}")

    for pattern in PLACEHOLDER_PATTERNS:
        if re.search(pattern, text, re.IGNORECASE):
            errors.append(f"Unresolved placeholder matched: {pattern}")

    ids: dict[str, list[str]] = {
        kind: re.findall(pattern, text) for kind, pattern in ID_KINDS.items()
    }
    for kind, values in ids.items():
        if not values:
            errors.append(f"No {kind} IDs found; use the stable ID contract.")

    module_section = section_body(text, "Module map") or ""
    flow_section = section_body(text, "Critical flows") or ""
    interface_section = section_body(text, "Interfaces and contracts") or ""
    trace_section = section_body(text, "Requirement traceability") or ""

    for label, section, pattern in (
        ("Module map", module_section, ID_KINDS["module"]),
        ("Critical flows", flow_section, ID_KINDS["flow"]),
        ("Interfaces and contracts", interface_section, ID_KINDS["interface"]),
        ("Requirement traceability", trace_section, ID_KINDS["requirement"]),
    ):
        if not re.search(pattern, section):
            errors.append(f"## {label} does not contain its required stable IDs.")

    if status_match and status_match.group(1) == "Confirmed":
        unresolved = re.findall(
            r"\b(?:unresolved|open question|pending decision)\b|未决|待确认|讨论中|未探索",
            text,
            re.IGNORECASE,
        )
        if unresolved:
            errors.append("Confirmed architecture still contains unresolved decision markers.")

    if "Observed" not in text and "Confirmed decision" not in text:
        warnings.append("Consider distinguishing observed facts from confirmed decisions.")

    return {
        "valid": not errors,
        "document": str(path.resolve()),
        "status": status_match.group(1) if status_match else None,
        "counts": {kind: len(set(values)) for kind, values in ids.items()},
        "errors": errors,
        "warnings": warnings,
    }


def main() -> int:
    result = validate(parse_args().document)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
