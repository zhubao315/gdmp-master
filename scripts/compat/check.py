#!/usr/bin/env python3
"""升级兼容性自动检查：输入 checks JSON，输出 CompatibilityReport + GO / NO-GO / BLOCKED。

用法：python3 scripts/compat/check.py checks.json
checks.json 格式：{"checks":[{"area":"平台版本","status":"VERIFIED","evidence":"..."}, ...]}
status 使用六态证据状态。无输入 / 空 checks → BLOCKED；不得凭文档推断生产兼容。

必查十域（见 examples/compatibility-matrix.md）：
平台版本 JDK兼容性 SpringBoot兼容性 数据库兼容性 应用兼容性 组件兼容性 工作流兼容性 数据模型兼容性 权限兼容性 第三方接口兼容性
"""
import json
import os
import sys

REQUIRED_AREAS = [
    "平台版本", "JDK兼容性", "SpringBoot兼容性", "数据库兼容性", "应用兼容性",
    "组件兼容性", "工作流兼容性", "数据模型兼容性", "权限兼容性", "第三方接口兼容性",
]
ACCEPTABLE = {"VERIFIED", "CODE_DERIVED"}


def main():
    if len(sys.argv) < 2:
        print(json.dumps({
            "recommendation": "BLOCKED",
            "reason": "no checks input; cannot verify upgrade compatibility",
            "required_areas": REQUIRED_AREAS,
            "note": "GDMP has no AI Skill runtime; this tool does not execute anything",
        }, ensure_ascii=False, indent=2))
        return 0
    with open(sys.argv[1], encoding="utf-8") as fh:
        doc = json.load(fh)
    checks = doc.get("checks", []) if isinstance(doc, dict) else []
    if not checks:
        print(json.dumps({"recommendation": "BLOCKED", "reason": "checks list empty",
                          "required_areas": REQUIRED_AREAS}, ensure_ascii=False, indent=2))
        return 0
    provided = {c.get("area") for c in checks}
    missing = [a for a in REQUIRED_AREAS if a not in provided]
    not_verified = [c.get("area") for c in checks
                    if c.get("area") in REQUIRED_AREAS and c.get("status") not in ACCEPTABLE]
    problems = []
    if missing:
        problems.append("missing areas: " + ", ".join(missing))
    if not_verified:
        problems.append("not verified: " + ", ".join(str(a) for a in not_verified))
    recommendation = "GO" if not problems else "NO-GO"
    print(json.dumps({
        "schema_version": "2.0",
        "skill_version": open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
            os.path.abspath(__file__)))), "VERSION"), encoding="utf-8").read().strip(),
        "platform_coordinate": "<commit + 台账>",
        "checks": checks,
        "recommendation": recommendation,
        "problems": problems,
        "approver_role": "change approver + platform owner + DBA(if DB)",
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
