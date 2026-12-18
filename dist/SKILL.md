---
name: gdmp-master
description: Enterprise Low-Code Platform Engineering & Governance。用于 GDMP 平台架构、应用生命周期、组件治理、工作流、数据、集成、升级兼容、备份恢复与变更审批。重要：GDMP 无原生 AI Skill Runtime，本技能是版本化运维知识包，不得宣称 AI 已加载或执行；生产默认只读，变更需审批。
---

# gdmp-master

## 1. 定位

GDMP 企业低代码平台工程治理知识体系。不只维护平台本身，也要治理平台上的应用、组件、工作流、数据源和业务资产。**知识包已安装 ≠ AI 执行能力已启用**；执行能力 `NOT_ENABLED`。

## 2. 范围与边界

- 目标端点从 `manifest.yaml` 读取并按授权环境注入；文档站（如 9191）**不是**产品后台。
- 已知栈与版本坐标：见 `manifest.yaml#compatibility` / FDE；无具体版本号时用 commit-hash + 现场台账。
- 不适用：AI-Agent 平台（属 `ai-agent-master`）；未取得证据的组件与能力。

## 3. 触发条件

GDMP / 无代码平台 / 设计器 / 组件 / 工作流 / 应用发布 / 数据源 / PostgreSQL / Tomcat / 部署 / 升级兼容性 / 备份 / 回滚 / 性能 / 治理 / 变更 / 受限 SSH 部署通道 / 容器命名 / 多服务器部署。

## 4. 工作原则

1. 证据优先：结论按 `ENGINEERING_STANDARDS.md` §1 标注 `VERIFIED / CODE_DERIVED / DOCUMENTED / ASSUMED / PENDING / NOT_APPLICABLE`；PENDING 不得作为操作依据。
2. 不宣称 AI 执行：仅可被人或外部 Agent 作为知识参考，GDMP 不会自动加载本包。
3. 生产只读：任何启停、发布、迁移、配置变更须审批；先 dry-run、先备份。
4. **DB 与应用回滚分离**：不得默认旧代码能直接访问新数据结构。
5. 升级必验历史应用：组件、流程、数据模型、权限逐项验收。
6. 不编造：无凭据、无源码的细节标 PENDING；不将文档站当产品后台。

## 5. 模块路由（按需加载一张卡 + 对应参考/runbook）

| 模块 | 路由卡 | 主要知识 | 执行入口 |
|---|---|---|---|
| Platform Architecture | `skills/platform-architecture.md` | `references/platform-architecture.md`、`references/services-and-dependencies.md` | `audit/gdmp-architecture-report-v2.md` |
| Application Lifecycle | `skills/application-lifecycle.md` | `references/application-lifecycle.md`、`references/application-governance.md`、`references/application-release-standard.md` | `runbooks/application-publish.md` |
| Designer & Component | `skills/designer-component.md` | `references/designer-operations.md`、`references/component-lifecycle.md` | `runbooks/application-publish.md` |
| Workflow Engineering | `skills/workflow-engineering.md` | `references/workflow-management.md` | `runbooks/workflow-diagnosis.md`、`runbooks/workflow-engineering.md` |
| Data Engineering | `skills/data-engineering.md` | `references/database-operations.md`、`references/database-change-safety.md`、`references/datasource-management.md` | `runbooks/database-engineering.md`、`runbooks/database-maintenance.md` |
| Integration Engineering | `skills/integration-engineering.md` | `references/integration-engineering.md` | `runbooks/workflow-diagnosis.md` |
| Upgrade Compatibility | `skills/upgrade-compatibility.md` | `references/upgrade-guide.md`、`references/migration-guide.md`、`examples/compatibility-matrix.md` | `runbooks/upgrade.md`、`runbooks/upgrade-decision.md`、`runbooks/rollback.md` |
| Backup & DR | `skills/backup-dr.md` | `references/backup-restore.md` | `runbooks/backup-restore-drill.md`、`runbooks/database-maintenance.md` |

部署运维增补（无独立路由卡，按需加载）：`runbooks/secure-deploy-channel.md`（受限 SSH 强制命令通道：白名单动作、fail-closed、公钥引导/吊销、双审计）、`references/container-naming.md`（容器命名 `<宿主 IP 段><端口缩写>` 运行时派生，多宿主防冲突）。

## 6. 加载规则

入口只保留判断与路由；一次任务最多加载 2–3 份 reference，具体操作再加载 runbook。产物结构见 `schemas/artifacts.schema.json`；模板见 `examples/`；未探测到的组件保留 PENDING，不虚构。

## 7. 输出与完成条件

输出包含：环境事实（含状态）、风险等级、前置条件、操作命令（占位符注明取值来源）、验收标准、回滚方案（应用与 DB 分开）、遗留不确定性；明确区分"知识包已安装"与"AI 执行未启用"。
完成条件：证据已记录、操作有审批、验收已执行、回滚方案已给出、版本兼容已校验；任一不满足则报告「未完成/受阻」。

## 8. 标准与已知限制

`ENGINEERING_STANDARDS.md` 为唯一口径；`CAPABILITY_MATRIX.md` 为模块索引；验证见 `tests/VALIDATION_REPORT.md`。
已知受阻：无后台/SSH/DB 凭据（PENDING）；无产品源码仓库；DB 恢复具体命令文档未提供；历史应用兼容性未验证。
硬性断言：`native_skill_runtime: false`、`ai_execution: not_enabled`，CI 每次校验。

## 9. 安装形态

`deploy/install.sh` 做版本化知识包安装：校验全包 SHA256 → 写入 `GDMP_KNOWLEDGE_HOME`（默认相对仓库 `.installed/<version>`，可覆盖）→ 生成安装登记。**不注册任何 AI 运行时**。
