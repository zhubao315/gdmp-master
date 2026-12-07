# 应用治理：资产清单 / 依赖 / 健康度 / 发布风险 / 升级兼容 / GO-NO-GO

> **证据状态**：`CODE_DERIVED`（应用/组件/流程模块范畴来自文档站 `audit/gdmp-module-inventory.md`；发布与备份要求来自 `references/application-lifecycle.md`）｜`ASSUMED`（健康度评分、风险评分与 GO/NO-GO 判据为本知识包建议流程，非 GDMP 原生功能）｜`PENDING`（现场应用台账、依赖、健康指标未采集）｜`NOT_APPLICABLE`（AI 自动评估/自动执行——GDMP 无 Skill Runtime）。
> 本文件提供**结构化模板与决策方法**，不填造任何现场数据；所有表格在采集前保持 PENDING。

## 1 适用场景

- 升级/迁移前的历史应用盘点与兼容性评估。
- 应用发布前风险评估、发布后健康度跟踪。
- 形成 GO / NO-GO 升级决策记录（对应 `runbooks/upgrade-decision.md`）。

## 2 应用资产清单（模板，PENDING）

| 字段 | 取值来源 | 状态 |
|---|---|---|
| 应用 ID / 名称 / 版本 | 现场应用管理后台导出 | PENDING |
| 责任人 / 业务等级 | 现场台账 | PENDING |
| 发布介质（WAR/pkg/配置）SHA256 | 现场介质与 `sha256sum` | PENDING |
| 数据库 / schema | `application-default.properties`、现场台账 | PENDING |
| 使用组件清单与版本 | 组件中心导出 | PENDING |
| 关联流程定义与在途实例数 | 工作流后台只读查询 | PENDING |
| 自定义表 / 手工索引 / 脚本 | 数据库只读巡检 | PENDING |
| 最近备份位置与时间 | 备份台账 | PENDING |
| 发布历史（时间/版本/审批单/介质 SHA256/结果） | 发布台账 | PENDING |
| 应用健康度评级 | `audit`/运行维护只读巡检 | PENDING |
| 应用风险等级 HIGH/MEDIUM/LOW | 发布风险评估 §5 | PENDING |
| 数据源依赖（类型/账号归属，不写账号） | 数据源配置只读快照 | PENDING |

## 3 应用依赖关系（模板，PENDING）

记录每条边：`应用 → {数据源, 组件, 流程, 接口/MQ, 第三方系统, 文件存储}`，标注 `方向 / 协议 / 关键性 / 失效影响 / 证据路径`。
- 依赖未采集 → `PENDING`；不得用"看起来没有依赖"代替证据。
- 共享依赖（主库、ActiveMQ、统一身份）变更时，必须评估所有依赖方（R6/R7）。

## 4 应用健康度（ASSUMED 评分口径）

| 维度 | 观测项 | 证据 |
|---|---|---|
| 可用性 | 登录、应用入口、错误码 1000/7001/7002/7100/7200/8001 | `references/permission-management.md` |
| 数据 | 主库连接、慢查询、卷使用率 | `references/database-operations.md` |
| 流程 | 在途实例、队列深度、Quartz 线程 | `references/workflow-management.md` |
| 组件/设计器 | 组件加载、设计器响应、样式字段 | `references/component-management.md`、`designer-operations.md` |
| 资源 | CPU/内存/GC/磁盘/inode | `references/performance-optimization.md` |

评分只作为内部优先级，不作为产品 SLA；未采集项标 PENDING，不按 0 分处理。

## 5 发布风险评估（模板）

| 维度 | 判定 | 门禁 |
|---|---|---|
| 影响面 | 全部/部分应用、是否跨实例 | 影响全部 → HIGH |
| 兼容性 | 历史应用/组件/流程/数据模型是否验证 | 未验证 → HIGH（R6） |
| 数据 | 是否涉及 DDL/DML/迁移 | 是 → HIGH，DB 方案独立（R7） |
| 可回滚 | 应用与 DB 备份是否可校验 | 缺一 → NO-GO |
| 窗口/审批 | 变更单、窗口、owner 审批 | 缺一 → NO-GO |

## 6 升级兼容性报告（模板）

字段：知识包版本、平台坐标（commit + 台账）、升级路径、应用兼容性结论、组件兼容性结论、流程兼容性结论（含在途实例）、数据模型兼容性结论、权限兼容性结论、测试环境证据（命令+输出摘要）、遗留 PENDING 项、结论（GO / NO-GO / 受阻）与审批人。
> 每一项必须附证据状态；未测试项写 `NOT_TESTED`，不得写"通过"。

## 7 GO / NO-GO 判据（ASSUMED，须平台 owner 确认）

**GO** 需同时满足：应用/DB 备份可校验；测试环境关键应用、组件、流程、登录/报表/附件冒烟通过；兼容性报告无未关闭 HIGH 项；审批与窗口齐全；应用与 DB 回退点各自可用并已演练。
**NO-GO**：任一 HIGH 项未关闭、无备份、兼容性未验证、无审批、回退点缺失、或存在未解释的 `relation already exists`/`值太长了(128)` 等已知故障信号。
**受阻**：缺后台/DB/宿主机凭据导致无法验证 → 报告受阻，不得降级为 GO。

## 8 自动化测试与验收

- 静态：模板字段齐全、引用完整、无 AI 执行表述、门禁标记存在 → 验证框架检查。
- 环境相关：资产清单采集、健康度、兼容性测试 → NOT_TESTED（需授权）。
- `NOT_APPLICABLE`：AI 自动评估/自动执行（GDMP 无 Skill Runtime）。

**验收条件**：决策记录包含资产清单、依赖、健康度、发布风险、兼容性报告、GO/NO-GO 与审批人；每一项有证据状态；PENDING 项未被当作通过。
