# 模板：Application Inventory（应用资产清单）

> 状态：模板，所有行为 `PENDING`（无产品后台/DB 授权）。字段来源：现场台账、应用管理后台只读导出、交付文档。
> 机器契约：`schemas/artifacts.schema.json#/$defs/applicationInventoryEntry`。

| 字段 | 取值来源 | 状态 |
|---|---|---|
| 应用 ID / 名称 | 后台导出 | PENDING |
| 负责人角色（非账号） | 现场台账 | PENDING |
| 应用版本 / 发布号 | 版本记录 | PENDING |
| 当前状态（运行/停用/待发布） | 后台导出 | PENDING |
| 组件依赖 | 组件中心导出 | PENDING |
| 数据源依赖 | 数据源配置只读快照 | PENDING |
| 工作流依赖（定义 + 在途实例数） | 工作流后台只读查询 | PENDING |
| 发布历史（时间/版本/审批单/介质 SHA256） | 发布台账 | PENDING |
| 健康度（可用性/错误码/资源/流程/组件） | `references/application-governance.md` | PENDING |
| 风险等级 HIGH/MEDIUM/LOW | 发布风险评估 | PENDING |
| 备份位置与最近备份时间 | 备份台账 | PENDING |
| 证据状态 | 六态之一 | PENDING |

## 纪律

- 未采集字段保持 PENDING，不填"无"、不填 0、不写"正常"。
- 应用回滚与数据库回滚分开记录（R7）。
- 应用「AI 能力」是业务功能，不是 Skill Runtime；本包不宣称 AI 执行。
