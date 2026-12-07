# 模板：Compatibility Report + GO / NO-GO 建议

> 状态：模板。机器生成：`python3 scripts/compat/check.py checks.json`。
> 契约：`schemas/artifacts.schema.json#/$defs/compatibilityReport`。

## 抬头

| 字段 | 值 |
|---|---|
| 变更编号 | `<CHG-...>` |
| 知识包版本 | `<VERSION>` |
| 当前平台坐标 | `<commit + 台账>`（PENDING） |
| 目标版本 | `<目标 commit/版本>`（PENDING） |
| 升级路径 | `<当前 → 目标 → 中间基线？>`（PENDING） |
| 审批人角色 | `<变更审批人 + platform owner + DBA>` |
| 生成时间 | `<ISO-8601>` |

## 十域检查结果（状态为六态之一；证据路径必填）

| 检查域 | 状态 | 证据 | 备注 |
|---|---|---|---|
| 平台版本 | PENDING | — | commit + 台账确认 |
| JDK兼容性 | PENDING | — | 目标容器 JDK8 / 目标 JDK 核对 |
| SpringBoot兼容性 | PENDING | — | 1.5.22 → 目标依赖差异测试 |
| 数据库兼容性 | PENDING | — | PG 16.16 → 目标；驱动与 schema 检查 |
| 应用兼容性 | PENDING | — | 历史应用抽样/全量回归 |
| 组件兼容性 | PENDING | — | 自定义组件/功能插件矩阵 |
| 工作流兼容性 | PENDING | — | 流程定义 + 在途实例 + 节点 |
| 数据模型兼容性 | PENDING | — | `GdmpTableMigrate` + 手工表/索引清单 |
| 权限兼容性 | PENDING | — | 用户/角色/组织/菜单/数据范围 |
| 第三方接口兼容性 | PENDING | — | REST/MQ/SSO/文件/第三方清单 |

## 结论

- **建议：** `GO` / `NO-GO` / `BLOCKED`（当前：PENDING → BLOCKED）
- **未关闭 HIGH 项：** `<list>`
- **遗留 PENDING 项：** `<list>`
- **回滚方案：** 应用与 DB 分别预案（`runbooks/rollback.md`）；不得默认互逆。
- **GO 判据：** 十域均有 VERIFIED / CODE_DERIVED 证据；备份三项可校验；测试环境冒烟通过；无未关闭 HIGH 项；审批 + 窗口齐全。
- **NO-GO 判据：** 任一 HIGH 项未验证、备份缺失、历史应用验证失败、兼容性 FAIL。
- **BLOCKED：** 缺后台/DB/宿主机授权或关键 PENDING → 报告受阻，不得降级为 GO。
