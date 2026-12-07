# 集成工程（API / 消息队列 / 第三方系统）

> **证据状态**：`DOCUMENTED`（接口类型与对象来自产品文档 `references/services-and-dependencies.md` §4）｜`CODE_DERIVED`（WAR 中 ActiveMQ 5.16.8、cas-client 3.5.0、内置多库驱动实测）｜`PENDING`（现场接口清单、队列深度、第三方凭据与连通性）｜`NOT_APPLICABLE`（AI Agent/MCP 集成——WAR 无相关组件）。
> 生产只读；接口/队列/配置变更须审批 + dry-run；不得借"AI 助手/MCP/扩展接口"绕过平台权限体系。

## 1 适用场景

- 升级/迁移前的外部依赖盘点与故障域识别。
- 接口调用异常、队列积压、SSO/第三方系统不通的诊断。
- 依赖变更后的回归验收。

## 2 接口形态与证据

| 形态 | 证据 | 现场状态 |
|---|---|---|
| REST / HTTP | 产品接口引擎文档（DOCUMENTED） | 清单 PENDING |
| WebService / Socket | 产品接口引擎文档（DOCUMENTED） | PENDING |
| JDBC / 数据库直连 | 内置多库驱动（CODE_DERIVED） | PENDING |
| 文件交换 | 文件存储 `file.storage.type=0/1`（CODE_DERIVED） | PENDING |
| 消息队列 | ActiveMQ 5.16.8（CODE_DERIVED）；文档另记 Artemis 2.17.0/Hawtio（关系待确认） | PENDING |
| 单点登录 | cas-client 3.5.0（CODE_DERIVED） | PENDING |
| 第三方（OA/ERP/财务/短信邮件/内容中心） | 产品文档（DOCUMENTED） | PENDING |

> 文档提到 MQ "Artemis 2.17.0 / Hawtio 4.14.x" 与 WAR 中 ActiveMQ 5.16.8 的关系**待确认**；不得据此推断现场队列实现。

## 3 标准诊断顺序（只读）

1. 只读盘点接口/队列/第三方清单，标注每项的证据状态与责任人。
2. 先统计：HTTP 错误码分布、队列深度、连接数、失败重试次数；再看单条报文（脱敏）。
3. 分层定位：网络/边界 → 平台接口引擎 → MQ → 第三方系统；用只读探测逐层缩小。
4. 队列清理（如 `scheduledTask.event.queue`）会丢消息，属 HIGH 变更，须评估影响并审批。
5. 记录结果到 runbook 的"记录和验证"表，附证据状态。

## 4 风险门禁

- 第三方与 MQ 属共享依赖：变更须评估全部依赖应用（见 `references/application-governance.md` §3）。
- 禁止在公开文档记录第三方账号、Token、连接串；只写"受控环境注入"。
- 禁止自建与平台权限脱节的远程执行通道；未来若出现受控 AI 接口，须经审批并纳入平台权限体系。

## 5 自动化测试与验收

| 测试 | 状态 |
|---|---|
| 接口清单模板字段与引用完整性 | 静态检查 |
| 无 AI 执行表述断言 | 静态检查 |
| 现场连通性/队列深度采集 | NOT_TESTED（需授权） |
| 第三方回归 | NOT_TESTED |

**验收条件**：每项依赖有形态、证据、状态、责任人和失效影响；PENDING 项未被当作已验证；未发生权限绕过。
