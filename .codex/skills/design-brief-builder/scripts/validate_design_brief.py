#!/usr/bin/env python3
"""Validate deterministic structure of Design-Brief.md."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


REQUIRED = (
    "Design Grilling 状态",
    "Design Read",
    "设计旋钮",
    "设计原则",
    "参考与反参考",
    "设计系统与平台",
    "色彩方向",
    "字体与内容声音",
    "形状、材质与图像",
    "布局与空间",
    "组件与状态",
    "Motion Intent",
    "响应式与可访问性",
    "页面级决定",
    "Anti-patterns",
)
PLACEHOLDER = re.compile(r"\bTBD\b|\bTODO\b|\[待补充\]|<待补充>", re.IGNORECASE)
UNRESOLVED = ("未探索", "讨论中", "待确认")


def validate(path: Path) -> dict[str, object]:
    path = path.resolve()
    errors: list[str] = []
    warnings: list[str] = []
    if not path.is_file():
        return {"valid": False, "path": str(path), "errors": ["file not found"], "warnings": []}

    content = path.read_text(encoding="utf-8")
    if not re.search(r"^#\s+Design Brief:\s+.+$", content, re.MULTILINE):
        errors.append("missing '# Design Brief: <name>' title")
    for section in REQUIRED:
        if not re.search(rf"^##\s+{re.escape(section)}\s*$", content, re.MULTILINE):
            errors.append(f"missing required section: {section}")

    placeholders = sorted({m.group(0) for m in PLACEHOLDER.finditer(content)})
    if placeholders:
        errors.append("blocking placeholders found: " + ", ".join(placeholders))

    for dial in ("DESIGN_VARIANCE", "MOTION_INTENSITY", "VISUAL_DENSITY"):
        match = re.search(rf"\|\s*{dial}\s*\|\s*(\d{{1,2}})\s*\|", content)
        if not match:
            errors.append(f"missing design dial: {dial}")
        elif not 1 <= int(match.group(1)) <= 10:
            errors.append(f"{dial} must be between 1 and 10")

    if "Status: Confirmed" in content and "借鉴的具体方面" in content:
        errors.append("Confirmed brief still contains reference template text")
    if "Status: Confirmed" in content:
        unresolved = [state for state in UNRESOLVED if state in content]
        if unresolved:
            errors.append("Confirmed brief contains unresolved design grilling states: " + ", ".join(unresolved))
    if len(re.findall(r"^##\s+", content, re.MULTILINE)) > 24:
        warnings.append("brief may be over-structured; review for unnecessary sections")

    return {
        "valid": not errors,
        "path": str(path),
        "errors": errors,
        "warnings": warnings,
        "note": "Taste, coherence, and Product Spec alignment require visual semantic review.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("design_brief", type=Path)
    args = parser.parse_args()
    result = validate(args.design_brief)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
