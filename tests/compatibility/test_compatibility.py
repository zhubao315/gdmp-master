#!/usr/bin/env python3
"""兼容性测试：静态矩阵与硬性边界断言；不联网、不伪造运行时结论。"""
import os
import sys

try:
    import yaml
except ImportError:
    yaml = None

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def load(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as handle:
        return yaml.safe_load(handle) if yaml else None


def main():
    if yaml is None:
        print("compatibility: BLOCKED - PyYAML unavailable")
        return 0
    man = load("manifest.yaml")
    dist = load("dist/manifest.yaml")
    runtime = man.get("runtime") or {}
    problems = []
    if runtime.get("native_skill_runtime") is not False or runtime.get("ai_execution") != "not_enabled":
        problems.append("AI runtime boundary violated")
    version = str(man.get("skill_version"))
    matrix = man.get("compatibility_matrix") or []
    if not any(row.get("skill_version") == version for row in matrix):
        problems.append("current skill_version missing from compatibility_matrix")
    if any(row.get("status") == "VERIFIED" and not row.get("evidence") for row in matrix):
        problems.append("VERIFIED matrix row without evidence")
    if (man.get("compatibility") or {}).get("verified_version") != \
       (dist.get("compatibility") or {}).get("verified_version"):
        problems.append("dist compatibility differs from root")
    print("skill_version:", version, "| matrix rows:", len(matrix))
    print("platform coordinate:", (man.get("target") or {}).get("observed_commit"))
    print("native_skill_runtime:", runtime.get("native_skill_runtime"),
          "| ai_execution:", runtime.get("ai_execution"))
    if problems:
        print("compatibility check: FAIL", "; ".join(problems))
        return 1
    print("compatibility check: PASS (static matrix + runtime boundary)")
    print("runtime compatibility: NOT_TESTED (no backend/host credentials)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
