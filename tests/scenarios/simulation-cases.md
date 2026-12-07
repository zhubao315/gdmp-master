# 模拟场景状态表（v2.0）

> 详细五段式流程见 `runbooks/simulation-scenarios.md` §十场景。本表只记录状态与证据。
> **全部 `NOT_TESTED`**：无生产授权；模拟场景未在测试环境执行；不得写 PASS。

| ID | 场景 | 状态 | 模拟就绪 | 证据路径 | 备注 |
|---|---|---|---|---|---|
| SC-01 | GDMP 服务不可用 | NOT_TESTED | 否 | — | 配置缺失 R5 vs 上游不可用区分 |
| SC-02 | 数据库连接池耗尽 | NOT_TESTED | 否 | — | 区分池耗尽与 DB 连接上限 |
| SC-03 | 工作流执行异常 | NOT_TESTED | 否 | — | 含节点/超时/重试/补偿 |
| SC-04 | 应用发布失败 | NOT_TESTED | 否 | — | `value too long 128`、组件冲突、pkg 校验 |
| SC-05 | 组件版本冲突 | NOT_TESTED | 否 | — | 兼容性矩阵 + `t_gdmp_file_item` |
| SC-06 | 数据源配置错误 | NOT_TESTED | 否 | — | 不回显密码；区分数据源/主库 |
| SC-07 | SQL 性能下降 | NOT_TESTED | 否 | — | EXPLAIN 前后 + 正确性 |
| SC-08 | 历史应用升级兼容检查失败 | NOT_TESTED | 否 | `examples/compatibility-report.md` | R6；十域检查 |
| SC-09 | 数据库升级后应用回滚 | NOT_TESTED | 否 | — | R7；应用回滚不等于 DB 回滚 |
| SC-10 | 数据库备份恢复演练 | NOT_TESTED | 否 | — | 备份成功 ≠ 恢复成功 |

## 执行后规则

1. 仅在授权测试环境/模拟数据执行；审批 + 备份 + 回退点。
2. 仅当实际执行且验收通过才能改 PASS；失败写 FAIL；受阻写 BLOCKED；未执行 NOT_TESTED；不适用 NOT_APPLICABLE。
3. 每场景证据路径指向可复核文件；不得填"已完成"。
4. 未关闭改进项进入 `examples/change-record.md` 与迭代计划。
5. `native_skill_runtime: false`、`ai_execution: not_enabled` 不受场景测试影响。
