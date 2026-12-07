# 模板：Component Registry（组件资产登记）

> 状态：模板，全部 `PENDING`。字段来源：组件中心导出、WAR/介质清单、现场台账。
> 契约：`schemas/artifacts.schema.json#/$defs/componentRegistryEntry`。

| 字段 | 取值来源 | 状态 |
|---|---|---|
| 组件 ID / 名称 | 组件中心 | PENDING |
| 类型（builtin / custom / plugin） | 组件中心 | PENDING |
| 版本 | 组件中心 / 介质 | PENDING |
| 来源（组件中心/自定义/第三方） | 台账 | PENDING |
| 校验值 SHA256 | 介质 `sha256sum` | PENDING |
| 依赖组件列表 | 组件依赖图 | PENDING |
| 兼容平台版本坐标 | 兼容性报告 | PENDING |
| 发布/回滚介质与操作号 | 发布台账 | PENDING |
| 安装状态与证据状态 | 只读巡检 | PENDING |

## 组件兼容性矩阵（模板）

| 组件 ID | 组件版本 | 平台坐标 | 兼容状态 | 证据 | 备注 |
|---|---|---|---|---|---|
| `<component-id>` | `<version>` | `<commit/台账>` | PENDING | — | 未在测试环境验证前不得写 VERIFIED |

## 纪律

- 自定义组件/功能插件是平台扩展机制，**不是 AI Skill**；不得把知识包文件当组件安装。
- 组件上传主键冲突清理 SQL 属 HIGH 变更，须审批 + 备份 + WHERE 命中核对（见 `references/component-lifecycle.md`）。
- 组件元数据（DB）与组件包（应用）回滚分别制定（R7）。
