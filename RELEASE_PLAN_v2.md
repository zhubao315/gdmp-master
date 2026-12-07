# GDMP Master v2.0 发布计划

## 1 版本与范围

- 版本：`2.0.0`（MAJOR：结构升级与治理能力扩展；不新增产品能力声明）。
- 定位：**Enterprise Low-Code Platform Engineering & Governance**；不只维护平台，还治理应用、组件、工作流、数据源与业务资产。
- 边界：无 AI Skill Runtime；文档站非产品后台；无生产授权；应用回滚与数据库回滚分离。

## 2 交付物清单

| # | 交付物 | 路径 | 状态 |
|---|---|---|---|
| 1 | GDMP 完整架构报告 | `audit/gdmp-architecture-report-v2.md` | 完成（证据分级 + 版本差异 + PENDING） |
| 2 | 应用资产治理模型 | `references/application-governance.md` + `references/application-lifecycle.md` + `references/application-release-standard.md` + `examples/application-inventory.md` | 完成 |
| 3 | 组件生命周期管理模型 | `references/component-lifecycle.md` + `references/component-management.md` + `examples/component-registry.md` + `examples/compatibility-matrix.md`（组件兼容性） | 完成 |
| 4 | 工作流诊断手册 | `runbooks/workflow-diagnosis.md` + `runbooks/workflow-engineering.md` + `references/workflow-management.md` | 完成 |
| 5 | 数据库运维手册 | `runbooks/database-engineering.md` + `runbooks/database-maintenance.md` + `references/database-operations.md` + `references/database-change-safety.md` | 完成 |
| 6 | 应用发布规范 | `references/application-release-standard.md` + `runbooks/application-publish.md` + `examples/change-record.md` | 完成 |
| 7 | 版本兼容性矩阵 | `examples/compatibility-matrix.md` + `examples/compatibility-report.md` + `scripts/compat/check.py` + `manifest.yaml#compatibility_matrix` | 完成（内容 PENDING，工具已测逻辑） |
| 8 | 升级与回滚方案 | `references/upgrade-guide.md` + `references/migration-guide.md` + `runbooks/upgrade.md` + `runbooks/rollback.md` + `runbooks/upgrade-decision.md` | 完成 |
| 9 | 备份恢复规范 | `references/backup-restore.md` + `examples/backup-dr-plan.md` + `runbooks/backup-restore-drill.md` + `scripts/backup/verify.py` | 完成 |
| 10 | 自动化检查脚本 | `scripts/platform_baseline/collect.py` `scripts/templates/check.py` `scripts/db_health/collect.py` `scripts/compat/check.py` `scripts/backup/verify.py` `scripts/schemas/validate_artifacts.py` | 完成（只读/离线，逻辑已测） |
| 11 | 完整测试报告 | `tests/VALIDATION_REPORT.md` + 21 项框架 + CI + `tests/scenarios/simulation-cases.md` | 完成（FAIL=0；场景 NOT_TESTED） |
| 12 | v2.0 发布说明 | `RELEASE_NOTES.md` | 完成 |

## 3 十大模拟场景

见 `runbooks/simulation-scenarios.md` + `tests/scenarios/simulation-cases.md`：

GDMP 服务不可用 · 数据库连接池耗尽 · 工作流执行异常 · 应用发布失败 · 组件版本冲突 · 数据源配置错误 · SQL 性能下降 · 历史应用升级兼容检查失败 · 数据库升级后应用回滚 · 数据库备份恢复演练。

全部 `NOT_TESTED`；无生产授权；模拟场景需在测试环境/模拟数据下由授权人执行；**不得伪造生产验证结果**。

## 4 升级实施原则（硬性）

1. 未经验证功能不写成真实功能。 2. 文档站不是产品后台。 3. 不假设可访问生产 DB/宿主机。
4. 不未经授权执行 DB 变更。 5. 应用回滚 ≠ DB 回滚。 6. 无历史应用验证不得宣布升级兼容。
7. 运行时能力一律 PENDING。 8. `native_skill_runtime: false`、`ai_execution: not_enabled` 永久保持。

## 5 发布前门禁（本地完成）

- [x] 版本五处一致（VERSION / manifest / package.json / dist/VERSION / dist/manifest）。
- [x] dist 与根目录 SKILL.md / manifest.yaml 同步；全包 SHA256SUMS + dist/SHA256SUMS。
- [x] 21 项检查 FAIL=0；四模板 + change record；schema；场景；备份；兼容；无 AI 运行时断言。
- [x] `releases/v1.0.0/`、`releases/v1.1.0/` 归档；tag `skill-v1.0.0`、`skill-v1.1.0` 不改写。

## 6 需 owner 执行

1. 审查 `v2.0-upgrade` diff → 合并 → 推送 tag `skill-v2.0.0` → 创建 GitHub Release。
2. 取得后台/SSH/DB 授权后逐项验证运行时能力与容量，并将 PENDING 升级。
3. 在测试环境执行 10 场景与恢复演练；仅实际通过后写 PASS，否则保持 NOT_TESTED/BLOCKED/FAIL。

## 7 回滚方案

- 知识包：恢复 `skill-v1.1.0`（或 `skill-v1.0.0`）资产；卸载本次知识包；复验 SHA256。
- 平台变更（若已在授权环境执行）：应用与 DB 分别回退，见 `runbooks/rollback.md`；禁止默认互逆。
