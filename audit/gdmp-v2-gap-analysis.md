# GDMP Master v2.0 差距分析（Stage 0，2026-12-07）

> 基线：分支 `engineering-upgrade` HEAD `d7796f5`（v1.1.0，77 个 tracked 文件）。逐文件读取后对照 v2.0 任务书。只读，未修改。
> 硬性事实必须保持：GDMP 无原生 AI Agent/Skill Runtime（`audit/gdmp-skill-runtime-audit.md`），本包是版本化运维知识包。

## 1. 八模块覆盖度

| v2.0 模块 | v1.1.0 现状 | 差距 | 等级 |
|---|---|---|---|
| Platform Architecture | `references/platform-architecture.md`、`deployment-architecture.md`、`services-and-dependencies.md` | 缺平台架构基线（版本/栈/拓扑/安全边界）结构化报告与版本差异报告 | 高 |
| Application Lifecycle | `application-governance.md` 提供资产清单/依赖/健康度/发布风险/GO-NO-GO 模板 | 缺负责人、版本、发布历史、风险等级的结构化登记与发布规范 | 高 |
| Designer & Component | `designer-operations.md`、`component-management.md` | 缺组件注册机制、版本管理、依赖、兼容性矩阵、发布回滚的体系化模型 | 高 |
| Workflow Engineering | `workflow-management.md`、`runbooks/workflow-diagnosis.md` | 缺流程定义/版本/实例/节点/任务/超时/重试/补偿/历史兼容的诊断与恢复手册 | 高 |
| Data Engineering | `database-operations.md`、`datasource-management.md`、`database-change-safety.md` | 缺 PG 健康检查、SQL 性能、锁等待、长事务、索引、一致性、迁移的自动化检查 | 高 |
| Integration Engineering | `integration-engineering.md`（v1.1 新增） | 缺 REST/ActiveMQ/消息可靠性/重试幂等/超时/鉴权/异常恢复的专项手册 | 中高 |
| Upgrade Compatibility | `upgrade-guide.md`、`runbooks/upgrade-decision.md` | 缺自动检查脚本与 Compatibility Report（平台/JDK/Spring/DB/应用/组件/流程/数据/权限/第三方 10 项） | 高 |
| Backup & DR | `backup-restore.md`、`database-change-safety.md` | 缺 RPO/RTO、恢复演练、恢复验证、备份成功≠恢复成功的明确区分 | 高 |

## 2. 工程治理缺口

- 四个关键模板未落盘：Application Inventory、Component Registry、Compatibility Matrix、Migration Safety Checklist。
- 变更管理机制字段（原因/影响/风险/审批/备份状态/预演/执行/回滚）散落在 runbook 表格，无统一模板与 schema。
- 无 `skills/`、`schemas/`、`examples/` 目录；SKILL.md 62 行，含具体端点，应收敛为路由入口。
- 无自动化检查脚本（平台基线、DB 健康检查、兼容性评估、备份校验、清单校验）。

## 3. 场景缺口

- `tests/scenarios/cases.md` 16 条全部"待执行"，未覆盖 v2.0 要求的 10 个场景，且无"注入/模拟 → 预期检测 → 诊断 → 恢复 → 验收证据"五段式。
- 无生产授权 → 全部 `NOT_TESTED`，不得伪造。

## 4. 约束与风险

- 不将文档功能描述写成已验证运行时能力；9191 是文档站不是产品后台。
- 不假设可访问生产 DB/宿主机；不执行未授权 DB 变更；应用回滚 ≠ DB 回滚。
- 无历史应用验证不得宣布升级兼容；运行时能力一律 PENDING。
- GDMP 无 Skill Runtime 事实由 CI 硬性断言，不得破坏。

## 5. 执行计划（小步提交）

1. 结构 + schemas + 四个模板 + SKILL.md 路由化 + manifest v2 字段
2. Platform Architecture 基线报告 + 版本差异
3. Application Lifecycle + Component Lifecycle（含兼容性矩阵）
4. Workflow Engineering + Data Engineering + Integration Engineering
5. Upgrade Compatibility 自动检查 + Backup/DR 规范
6. 10 个模拟场景 + 变更管理模板
7. 验证框架扩展 + CI
8. v2.0.0 发布（版本/CHANGELOG/Release Notes/发布计划/校验和/tag）
