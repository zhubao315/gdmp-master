# gdmp-master

<p align="center">
  <strong>Enterprise Low-Code Platform Engineering & Governance</strong><br>
  GDMP 无代码平台工程治理知识包 · 应用/组件/工作流/数据/集成 · 升级兼容 · 备份恢复
</p>

<p align="center">
  <img alt="Skill" src="https://img.shields.io/badge/skill-gdmp--master%20v2.0.0-7c3aed?style=flat-square">
  <img alt="Platform" src="https://img.shields.io/badge/platform-GDMP%20no--code-2563eb?style=flat-square">
  <img alt="Execution" src="https://img.shields.io/badge/AI%20execution-not%20enabled-ef4444?style=flat-square">
</p>

> 重要：GDMP **没有 AI Agent/Skill 运行时**（WAR 中无 ai-agent/mcp/skill/llm/vector/embedding 组件，文档「AI 能力」是业务功能）。本包是**版本化运维知识包**，`native_skill_runtime: false`、`ai_execution: not_enabled`。「知识包已安装」≠「AI 执行能力已启用」。

## 一条命令安装

```bash
npm install -g github:zhubao315/gdmp-master#skill-v2.0.0
gdmp-master                      # 安装知识包到 ~/.config/opencode/skills
gdmp-master --check-only
gdmp-master --dry-run            # 预演安装目标，不写入
gdmp-master --uninstall
```

免安装运行：`npx github:zhubao315/gdmp-master#skill-v2.0.0`
历史标签 `skill-v1.0.0`、`skill-v1.1.0` 保留；资产归档于 `releases/`，tag 不改写。

## 专业模块

| 模块 | 入口 | 主要产物 |
|---|---|---|
| Platform Architecture | `skills/platform-architecture.md` | `audit/gdmp-architecture-report-v2.md`（架构 + 版本差异 + 基线） |
| Application Lifecycle | `skills/application-lifecycle.md` | `references/application-governance.md`、`application-release-standard.md`、`examples/application-inventory.md` |
| Designer & Component | `skills/designer-component.md` | `references/component-lifecycle.md`、`examples/component-registry.md` |
| Workflow Engineering | `skills/workflow-engineering.md` | `runbooks/workflow-diagnosis.md` + `workflow-engineering.md` |
| Data Engineering | `skills/data-engineering.md` | `runbooks/database-engineering.md` + `database-maintenance.md` + `references/database-change-safety.md` |
| Integration Engineering | `skills/integration-engineering.md` | `references/integration-engineering.md` + `runbooks/integration-recovery.md` |
| Upgrade Compatibility | `skills/upgrade-compatibility.md` | `examples/compatibility-matrix.md` + `compatibility-report.md` + `scripts/compat/check.py` + `runbooks/upgrade-decision.md` |
| Backup & DR | `skills/backup-dr.md` | `references/backup-restore.md` + `examples/backup-dr-plan.md` + `runbooks/backup-restore-drill.md` + `scripts/backup/verify.py` |

十个模拟场景见 `runbooks/simulation-scenarios.md`（全部 `NOT_TESTED`）。四个关键模板 + 变更记录见 `examples/`；产物契约见 `schemas/`。

## 工程标准

`ENGINEERING_STANDARDS.md`（六态证据、FDE、11 节 Runbook Schema、风险分级、审批、兼容、验证、发布）；`CAPABILITY_MATRIX.md`；变更管理机制；**备份成功 ≠ 恢复成功**；**应用回滚 ≠ 数据库回滚**。

## 真实验证状态

- ✅ v2.0.0 知识包结构校验：21 项框架 FAIL=0；本地临时 install / verify / uninstall 读回一致；全包 SHA256 通过。
- ⚠️ 文档站（如 9191）不是产品后台；产品实例按授权注入。
- ⚠️ 无 GDMP 后台/SSH/DB 授权：运行时功能、容量基线、历史应用验证、场景测试标 `PENDING` / `NOT_TESTED`；未伪造。
- ✅ `native_skill_runtime: false`、`ai_execution: not_enabled`（CI 每次断言）。

## 目录

```
SKILL.md（路由入口）/ manifest.yaml / VERSION / CHANGELOG.md
ENGINEERING_STANDARDS.md / CAPABILITY_MATRIX.md / RELEASE_NOTES.md / RELEASE_PLAN_v2.md
skills/      8 张模块路由卡
audit/       8 份环境审计 + 工程审计 + v2 差距分析 + v2 架构报告
references/  23 篇专业参考
runbooks/    17 个标准操作流程（11 节结构）
scripts/     采集器 + 自动化检查 + 21 项统一验证 + schema 校验
tests/       结构/兼容/验证报告/安全与场景
schemas/     artifacts.schema.json
examples/    4 模板 + change record + 脱敏报告
deploy/      知识包 install/uninstall/verify-install
bin/         one-command installer（--dry-run + 护栏）
dist/        发布资产 + SHA256SUMS；releases/ 历史资产
```

## 验证

```bash
python3 scripts/validate-skill/validate.py            # 21 项；AI 执行为 NOT_APPLICABLE
python3 tests/compatibility/test_compatibility.py     # 无 Skill Runtime 断言 + 静态矩阵
python3 scripts/templates/check.py                     # 四模板 + change record
python3 scripts/schemas/validate_artifacts.py         # 产物契约
python3 scripts/compat/check.py checks.json           # GO / NO-GO / BLOCKED
python3 scripts/backup/verify.py <manifest>           # 备份完整性（不代表恢复成功）
```
