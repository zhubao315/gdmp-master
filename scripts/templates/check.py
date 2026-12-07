#!/usr/bin/env python3
"""检查四个关键治理模板与变更管理记录的字段完整性（结构级，不验证业务真实性）。"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

REQUIRED = {
    "examples/application-inventory.md": [
        "应用 ID", "负责人", "应用版本", "组件依赖", "数据源依赖", "工作流依赖",
        "发布历史", "健康度", "风险等级", "证据状态",
    ],
    "examples/component-registry.md": [
        "组件 ID", "类型", "版本", "来源", "依赖", "兼容", "SHA256", "回滚",
    ],
    "examples/compatibility-matrix.md": [
        "平台版本", "JDK 兼容性", "Spring Boot 兼容性", "数据库兼容性", "应用兼容性",
        "组件兼容性", "工作流兼容性", "数据模型兼容性", "权限兼容性", "第三方接口兼容性",
        "GO", "NO-GO",
    ],
    "examples/migration-safety-checklist.md": [
        "备份", "dry-run", "回滚", "WHERE", "审批", "DDL", "DML",
    ],
    "examples/change-record.md": [
        "变更原因", "影响范围", "风险等级", "审批人", "备份状态", "预演结果", "执行结果", "回滚结果",
    ],
}


def main():
    problems = []
    for rel, keywords in REQUIRED.items():
        fp = os.path.join(ROOT, rel)
        if not os.path.exists(fp):
            problems.append("missing " + rel)
            continue
        text = open(fp, encoding="utf-8").read()
        for kw in keywords:
            if kw not in text:
                problems.append("{0}: missing '{1}'".format(rel, kw))
    if problems:
        print("FAIL " + "; ".join(problems[:12]))
        return 1
    print("PASS: 4 governance templates + change record fields present (structure only)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
