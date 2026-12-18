# 能力模块矩阵（gdmp-master）

> 每个模块按七项设计：适用场景 / 证据要求 / 参考资料 / 标准 Runbook / 风险门禁 / 自动化测试 / 验收条件。
> 硬性边界：GDMP 无 AI Agent/Skill Runtime；`native_skill_runtime: false`、`ai_execution: not_enabled` 由 CI 断言。所有 Agent 路由/执行测试为 `NOT_APPLICABLE`。

## 1. Platform Architecture（平台架构与依赖治理）

- **适用场景**：接手 GDMP 实例、升级前确认技术栈与服务边界。
- **证据要求**：WAR jar 实测、配置必填项、HTTP 探测（VERIFIED/CODE_DERIVED）；运行时逐项（PENDING）；无后端源码（NOT_APPLICABLE 源码级审计）。
- **参考资料**：`references/platform-architecture.md`、`references/deployment-architecture.md`、`references/services-and-dependencies.md`、`references/container-naming.md`、`audit/gdmp-architecture.md`。
- **标准 Runbook**：`runbooks/health-check.md`、`runbooks/deploy.md`、`runbooks/secure-deploy-channel.md`。
- **风险门禁**：LOW（只读）；发现新依赖先更新 FDE。
- **自动化测试**：栈/依赖引用一致性、无 AI 执行表述（静态）；现场核实 NOT_TESTED。
- **验收条件**：架构图 + 服务清单 + 依赖边 + 证据状态齐全，且明确无 Skill Runtime。

## 2. Application Lifecycle（应用资产、开发、发布、版本）

- **适用场景**：升级/迁移前盘点应用资产、版本、介质；发布前风险评估。
- **证据要求**：应用台账/版本/介质 SHA256（PENDING）；发布流程要求（DOCUMENTED/CODE_DERIVED）。
- **参考资料**：`references/application-lifecycle.md`、`references/application-governance.md`、`audit/gdmp-module-inventory.md`。
- **标准 Runbook**：`runbooks/application-publish.md`、`runbooks/upgrade-decision.md`。
- **风险门禁**：发布 MEDIUM~HIGH；审批 + 测试验证 + 备份；DB 与应用回滚分离（R7）。
- **自动化测试**：资产清单模板字段完整性（静态）；实际采集 NOT_TESTED。
- **验收条件**：资产清单、依赖、健康度、发布风险、版本记录齐全，未填造数据。

## 3. Designer & Component（设计器与组件）

- **适用场景**：设计器配置变更、组件安装/兼容问题、升级后显示异常。
- **证据要求**：模块范畴（DOCUMENTED）；组件主键冲突处置 SQL（CODE_DERIVED）；运行时组件台账（PENDING）。
- **参考资料**：`references/designer-operations.md`、`references/component-management.md`。
- **标准 Runbook**：`runbooks/application-publish.md`、`runbooks/upgrade-decision.md`。
- **风险门禁**：组件安装/覆盖 MEDIUM；手工改库 RECORD HIGH（审批 + 备份 + WHERE 核对）。
- **自动化测试**：模板引用与敏感 SQL 标记（静态）；运行时 NOT_TESTED。
- **验收条件**：组件清单/版本/依赖/来源可查；AI 能力被正确解释为业务功能。

## 4. Workflow Engineering（执行 / 异常诊断 / 补偿）

- **适用场景**：流程超时、节点异常、队列积压、在途实例升级兼容。
- **证据要求**：Quartz/Hazelcast/ActiveMQ 配置（CODE_DERIVED）；流程实例运行时（PENDING）；流程兼容性风险 R6（VERIFIED 风险登记）。
- **参考资料**：`references/workflow-management.md`、`references/integration-engineering.md`。
- **标准 Runbook**：`runbooks/workflow-diagnosis.md`、`runbooks/upgrade-decision.md`。
- **风险门禁**：清队列/改流程数据 HIGH（会丢消息，审批 + 评估）；只读诊断 LOW。
- **自动化测试**：诊断步骤与证据引用（静态）；真实流程测试 NOT_TESTED。
- **验收条件**：在途实例/队列深度/错误码记录完整；禁止默认回滚能恢复流程数据。

## 5. Data Engineering（数据源 / 数据库 / SQL / 连接池）

- **适用场景**：慢查询、连接池、改表、备份恢复、跨库迁移。
- **证据要求**：PG 16.16/Druid/自动迁移行为（CODE_DERIVED）；现场库表与慢查询（PENDING）。
- **参考资料**：`references/datasource-management.md`、`references/database-operations.md`、`references/database-change-safety.md`、`audit/gdmp-data-architecture.md`。
- **标准 Runbook**：`runbooks/datasource-diagnosis.md`、`runbooks/database-maintenance.md`。
- **风险门禁**：DDL/DML/恢复 HIGH（审批 + 备份 + dry-run + 独立回滚）；只读查询 LOW。
- **自动化测试**：检查清单字段、敏感信息扫描（静态）；真实演练 NOT_TESTED。
- **验收条件**：数据库变更安全检查全部有状态；PENDING 项不进入 GO。

## 6. Integration Engineering（API / MQ / 第三方）

- **适用场景**：接口调用异常、队列积压、SSO/第三方不通的依赖定位。
- **证据要求**：接口形态（DOCUMENTED）、ActiveMQ/cas-client（CODE_DERIVED）、现场清单（PENDING）。
- **参考资料**：`references/integration-engineering.md`、`references/services-and-dependencies.md`。
- **标准 Runbook**：`runbooks/workflow-diagnosis.md`、`runbooks/health-check.md`。
- **风险门禁**：共享依赖变更须评估全部依赖应用；禁止绕过权限通道；不得虚构 MCP/AI 集成。
- **自动化测试**：无 AI 执行表述与引用完整性（静态）；连通性 NOT_TESTED。
- **验收条件**：依赖清单有形态、证据、状态、责任人与失效影响。

## 7. Upgrade Compatibility（历史应用 / 组件 / 流程 / 数据模型）

- **适用场景**：平台升级/迁移前的兼容性报告与 GO/NO-GO 决策。
- **证据要求**：WAR 变化与已知升级后现象（CODE_DERIVED）；测试环境兼容性证据（PENDING）。
- **参考资料**：`references/upgrade-guide.md`、`references/migration-guide.md`、`references/application-governance.md`、`audit/gdmp-risk-register.md`。
- **标准 Runbook**：`runbooks/upgrade.md`、`runbooks/upgrade-decision.md`、`runbooks/rollback.md`。
- **风险门禁**：R6/R7 HIGH；未关闭 HIGH 项即 NO-GO；缺凭据为受阻而非 GO。
- **自动化测试**：决策模板/门禁标记/版本一致（静态）；真实升级 NOT_TESTED。
- **验收条件**：兼容性报告五类结论（应用/组件/流程/数据模型/权限）附证据状态，决策记录有审批人。

## 8. Backup & DR（备份恢复 / 灾备 / 恢复演练）

- **适用场景**：升级前备份、恢复演练、故障恢复。
- **证据要求**：脚本/路径/配置（CODE_DERIVED）；现场备份内容与备份任务（PENDING）；恢复命令细节（PENDING，文档未给出）。
- **参考资料**：`references/backup-restore.md`、`references/database-change-safety.md`。
- **标准 Runbook**：`runbooks/upgrade-decision.md`、`runbooks/rollback.md`。
- **风险门禁**：恢复 HIGH；无业务写入实例演练；DB 与应用分别恢复；禁止未经备份的不可逆操作。
- **自动化测试**：备份对象清单与路径引用（静态）；恢复演练 NOT_TESTED。
- **验收条件**：备份三项（应用/配置/DB）可校验；演练记录齐全；未演练项标记 NOT_TESTED；AI 执行保持未启用。
