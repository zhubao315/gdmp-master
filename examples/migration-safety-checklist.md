# 模板：Migration Safety Checklist（迁移安全检查）

> 状态：模板，全部待填写。工具：`scripts/migration/check.py`。契约：`schemas/artifacts.schema.json#/$defs/migrationSafetyChecklist`。
> 生产默认只读；DDL/DML/迁移为 HIGH 变更，须审批 + 备份 + dry-run + 独立回滚方案。

## 变更前

- [ ] 变更原因与编号：`<变更单号>` / `<原因>`（PENDING）
- [ ] 影响范围：库/schema/表/应用/流程/第三方（PENDING）
- [ ] 只读取证：表结构、行数、连接数、锁等待、慢查询（PENDING）
- [ ] 备份：应用配置 + 数据库 + 工作流定义 + 文件附件，路径/SHA256/时间（PENDING）
- [ ] `GdmpTableMigrate` 行为核对：手工改表可能冲突（PENDING）
- [ ] 测试库演练结果：PASS / FAIL / BLOCKED / NOT_TESTED（PENDING）
- [ ] 回滚方案独立于应用：DB 恢复介质与命令已明确（PENDING）

## 执行中

- [ ] DML `DELETE/UPDATE` 先 `SELECT count(*)` 核对 WHERE 命中行（PENDING）
- [ ] DDL 确认锁窗口与备份（PENDING）
- [ ] 连接与 Druid 池水位监控（PENDING）
- [ ] 禁止硬编码密码、禁止无备份不可逆操作（流程门禁）

## 执行后

- [ ] 启动日志无 `relation already exists` / `值太长了(128)`（PENDING）
- [ ] 历史应用/组件/流程冒烟结果（PENDING）
- [ ] 索引重建（pkg 仅建默认索引，手工索引不导出）（PENDING）
- [ ] 变更记录填写完整：`examples/change-record.md`（PENDING）

## 禁止

- 不得默认「回滚 WAR 即回滚数据」（R7）。
- 不得在无历史应用验证时宣布升级兼容（R6）。
- 不得由知识包或脚本自动执行任何 DDL/DML（GDMP 无 Skill Runtime）。
