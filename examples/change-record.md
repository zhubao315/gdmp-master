# 模板：Change Record（变更管理记录）

> 状态：模板。契约：`schemas/artifacts.schema.json#/$defs/changeRecord`。
> 字段：变更原因 / 影响范围 / 风险等级 / 审批人 / 备份状态 / 预演结果 / 执行结果 / 回滚结果。

| 字段 | 内容 | 状态 |
|---|---|---|
| 变更编号 | `<CHG-YYYYMMDD-NN>` | PENDING |
| 变更原因 | `<原因与依据>` | PENDING |
| 影响范围 | `<应用/组件/流程/数据源/第三方>` | PENDING |
| 风险等级 | HIGH / MEDIUM / LOW（见 `ENGINEERING_STANDARDS.md` §4） | PENDING |
| 审批人（角色） | `<变更审批人 + 平台 owner + DBA（如涉及 DB）>` | PENDING |
| 备份状态 | `<应用/配置/DB/工作流/附件 路径 + SHA256 + 时间>` | PENDING |
| 预演结果 | PASS / FAIL / BLOCKED / NOT_TESTED（测试环境） | NOT_TESTED |
| 执行结果 | PASS / FAIL / BLOCKED / NOT_TESTED | NOT_TESTED |
| 回滚结果 | PASS / FAIL / NOT_APPLICABLE（未回滚须说明） | NOT_APPLICABLE |
| 验收证据 | `<探针/日志/冒烟/兼容性报告路径>` | PENDING |
| 遗留项 | `<PENDING 项清单>` | PENDING |

## 纪律

- 无审批记录的操作一律报告"未完成/受阻"。
- 备份成功 ≠ 恢复成功；恢复验证另见 `examples/backup-dr-plan.md`。
- 应用回滚与数据库回滚分别记录，不得合并为一条"已回滚"。
