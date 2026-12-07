# Skill Card — Data Engineering

- **触发**：数据库连接池、慢查询、锁等待、长事务、索引、数据模型、迁移与一致性。
- **事实源**：`references/database-operations.md`、`references/database-change-safety.md`、`runbooks/database-engineering.md`、`scripts/db_health/collect.py`。
- **输出**：数据库健康检查清单 + 性能诊断记录 + 迁移安全检查。
- **证据要求**：PG 16.16 / Druid 1.2.28 / `GdmpTableMigrate` 实测；现场库表与凭据 PENDING。
- **门禁**：DDL/DML/恢复 HIGH（审批+备份+dry-run）；只读查询 LOW。
- **禁止**：不硬编码密码；不把 DRUID/MQ 文档示例值当现场值；不自动执行 DB 变更。
