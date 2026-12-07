# 数据库变更安全检查

> **证据状态**：`CODE_DERIVED`（表/脚本/迁移行为来自 `references/database-operations.md`、`references/migration-guide.md`，原始证据为运维文档与故障记录）｜`ASSUMED`（检查清单为本知识包建议）｜`PENDING`（现场库表、行数、连接数、备份内容）｜`NOT_APPLICABLE`（由知识包自动执行任何 DDL/DML——GDMP 无 Skill Runtime）。
> 生产默认只读；所有 DDL/DML/恢复/清队列均为 HIGH 变更，须审批 + 备份 + dry-run + 独立回滚方案。

## 1 适用场景

- 升级/迁移前的表结构评估与手工改表审查。
- 发布后异常修复（如 `t_sys_config.app_to_logon_pic` 扩列、组件主键冲突清理）执行前的安全核对。
- 索引重建、备份恢复与数据回滚前的检查。

## 2 变更前检查清单（全部 PENDING，逐项登记证据）

- [ ] 已确认变更对象：库、schema、表、列、索引、预计影响行数（只读查询取证）。
- [ ] 已备份：应用配置 + 数据库（`pg_dump` / `mongodump` / `DataModelUtils.exportCIData`），并记录备份路径、时间与 SHA256。
- [ ] 已核对 `GdmpTableMigrate` 行为：应用启动会自动迁移实体表（`Daos.migration` 幂等 ALTER / `dao.create`），手工改表可能与其冲突。
- [ ] DDL 语句在测试库执行并验证；`ALTER TABLE ... TYPE varchar(4000)` 等扩列语句须确认无锁表窗口风险。
- [ ] DML `DELETE`/`UPDATE` 先 `SELECT count(*)` 核对 `WHERE` 命中行；如 `delete FROM gdmp.t_gdmp_file_item where file_uri like '%component_package_path%'`。
- [ ] 连接与池：Druid `maxActive/initialSize/maxWait` 现场值与变更期间峰值评估。
- [ ] 回滚方案独立于应用：DB 恢复命令/介质/时间已明确；不假设"回滚 WAR 即回滚数据"（R7）。
- [ ] 审批单、变更窗口、执行人与复核人齐全。

## 3 已知风险信号与处置

| 信号 | 根因（证据） | 处置 |
|---|---|---|
| `relation already exists` / exit 255 | `GdmpTableMigrate` 中间态库误判 | 停止发布，按部署文档"重置 schema 干净迁移"，DB 与代码方案分开 |
| `值太长了(128)` | `t_sys_config.app_to_logon_pic` 长度不足 | 审批后扩列至 `varchar(4000)` 并重导 pkg；保留改前备份 |
| 组件上传主键冲突 | `t_gdmp_file_item` 残留记录 | 先核对命中行并备份，再按文档 SQL 清理 |
| 手工索引丢失 | pkg 迁移仅建默认索引 | 按索引清单重建（见 `references/database-operations.md`） |
| MQ 队列积压（定时脚本崩溃后仍执行） | ActiveMQ `scheduledTask.event.queue` | 清理会丢消息，须评估影响并审批（见 `references/workflow-management.md`） |

## 4 禁止事项

- 禁止在知识包/脚本中硬编码数据库密码；凭据只从受控环境注入且不回显。
- 禁止无备份执行 `DROP`/`DELETE`/删卷/清队列；禁止把 DB 回退"顺带"进应用回退。
- 禁止依据文档示例值直接改生产（`pdumpath="/usr/pgsql-14/bin/"` 等示例与现场版本可能不一致）。
- 禁止宣称 AI 已执行或已审查数据库变更（无 Skill Runtime）。

## 5 自动化测试与验收

| 测试 | 状态 |
|---|---|
| 检查清单字段齐全、引用完整 | 静态检查 |
| 敏感信息扫描（密码/SQL 中的凭据） | 静态检查 |
| 真实 DDL/DML 演练 | NOT_TESTED（需授权测试库） |
| 备份可恢复性验证 | NOT_TESTED（需授权） |

**验收条件**：清单每项有证据状态与取值来源；PENDING 项关闭后才允许进入 GO/NO-GO；未演练项标记 NOT_TESTED。
