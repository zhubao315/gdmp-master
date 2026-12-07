# 模板：Compatibility Matrix（版本兼容性矩阵）

> 状态：模板；除历史文档证据外全部 PENDING。生成工具：`scripts/compat/check.py`。
> 契约：`schemas/artifacts.schema.json#/$defs/compatibilityReport`。

## 矩阵模板

| 检查域 | 当前坐标（来源） | 目标坐标 | 状态 | 证据 | 备注 |
|---|---|---|---|---|---|
| 平台版本 | commit `31e1f537`（页面/文档，DOCUMENTED） | `<目标>` | PENDING | `audit/gdmp-platform-audit.md` | 无具体版本号，用 commit + 台账 |
| JDK 兼容性 | Tomcat 9 / JDK8 Corretto（WAR/部署记录） | `<目标 JDK>` | PENDING | `audit/gdmp-architecture.md` | 未验证目标 JDK |
| Spring Boot 兼容性 | 1.5.22.RELEASE（WAR 实测） | `<目标版本>` | PENDING | `references/services-and-dependencies.md` | 依赖差异需测试验证 |
| 数据库兼容性 | PostgreSQL 16.16（WAR/配置实测） | `<目标版本>` | PENDING | `audit/gdmp-data-architecture.md` | 驱动 42.7.3 |
| 应用兼容性 | 历史应用台账 | 目标平台 | PENDING | `examples/application-inventory.md` | 无历史应用验证不得宣布兼容 |
| 组件兼容性 | 组件登记 | 目标平台 | PENDING | `examples/component-registry.md` | 自定义组件重点 |
| 工作流兼容性 | 流程定义 + 在途实例清单 | 目标平台 | PENDING | `references/workflow-management.md` | 在途实例最敏感 |
| 数据模型兼容性 | `GdmpTableMigrate` 行为 | 目标 WAR | PENDING | `references/database-change-safety.md` | 手工改表/索引不随 pkg 导出 |
| 权限兼容性 | 用户/角色/数据范围 | 目标平台 | PENDING | `references/permission-management.md` | 错误码 7100/7200 |
| 第三方接口兼容性 | REST/MQ/SSO 清单 | 目标平台 | PENDING | `references/integration-engineering.md` | MQ 实现关系待确认 |

## GO / NO-GO 判据

- `GO`：十项均有 VERIFIED/CODE_DERIVED 证据，无未关闭 HIGH 项，应用与 DB 备份可校验，测试环境冒烟通过，审批齐全。
- `NO-GO`：任一 HIGH 项未验证、备份缺失、兼容性报告存在 FAIL。
- `BLOCKED`：缺后台/DB/宿主机授权导致关键项 PENDING → 报告受阻，不得降级为 GO。

> 未取得运行时证据的能力一律 PENDING；不得把文档描述写成 VERIFIED。
