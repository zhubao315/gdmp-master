# 数据库工程手册（PostgreSQL / 连接池 / SQL / 索引 / 锁 / 迁移 / 一致性）

> GDMP 运维**知识包**；无 AI Skill Runtime。生产默认只读；DDL/DML/索引/恢复须审批 + 备份 + dry-run；应用与 DB 回滚分离（R7）。
> 日常备份脚本与维护清单见 `runbooks/database-maintenance.md`；DB 变更安全见 `references/database-change-safety.md`。

## 1 适用版本

- 主库 PostgreSQL 16.16（容器卷 `gdmp_pg2`/`gdmp_pg3`，驱动 42.7.3，schema `gdmp`）；Druid 1.2.28；GDMP 平台坐标 commit `31e1f537…`。
- 支持多库（MySQL/Oracle/Kingbase/DM/HighGo/MongoDB）但本手册以 PG 为准；具体数据源 PENDING。

## 2 适用环境

- GDMP 应用 + PostgreSQL 容器/实例；DB 账号只从受控环境注入，不回显。
- 数据源连接（GDMP 数据管理）与平台主库（Druid）分开诊断；数据源配置错误 ≠ 平台主库故障。

## 3 风险分级

- **HIGH**：DDL/DML、DROP/DELETE、改 schema、改表空间、迁移、索引重建、kill 长事务、恢复。
- **MEDIUM**：连接池/Druid 参数、超时、连接数调整。
- **LOW**：只读查询 `pg_stat_*`、慢查询、锁等待、表体积、连接数。

## 4 前置条件

- 审批、备份、dry-run、测试库演练、回滚方案；当前锁/事务状态已记录；低峰窗口。

## 5 诊断步骤（只读先行）

### 5.1 数据库健康检查

```sql
-- 只读；占位符取现场台账
SELECT 1;                                          -- 连通性
SHOW server_version;                               -- 版本
SELECT count(*) FROM pg_stat_activity;             -- 连接数
SELECT count(*) FROM pg_stat_activity WHERE state = 'idle in transaction';
SELECT pg_is_in_recovery();                        -- 主从角色
```
- 卷/磁盘使用率、inode、备份最近时间、`GdmpTableMigrate` 启动日志无 `relation already exists`。

### 5.2 连接池（Druid）

- `maxActive=50 / initialSize=5 / maxWait=60000 / testWhileIdle=true` 为配置示例；现场值 PENDING。
- 观察 active/idle/waiting、创建/销毁、`removeAbandoned`、获取连接超时；池耗尽与 DB 连接上限分开判断。

### 5.3 SQL 性能 / 慢查询

- 先统计 Top N 慢查询，再取单条 `EXPLAIN`（只读 `EXPLAIN`，慎用 `EXPLAIN ANALYZE`）。
- 关注全表扫描、大结果集、N+1、排序/临时文件、过滤条件与 JSON 字段表达式索引（见 `references/database-operations.md`）。

### 5.4 锁等待与长事务

```sql
SELECT pid, state, wait_event_type, wait_event, query_start FROM pg_stat_activity;
SELECT locktype, mode, granted, pid FROM pg_locks WHERE NOT granted;
SELECT pid, query_start, xact_start FROM pg_stat_activity WHERE xact_start IS NOT NULL ORDER BY xact_start;
```
- 杀事务/连接（`pg_cancel_backend`/`pg_terminate_backend`）属变更，须审批 + 影响评估。

### 5.5 索引设计

- 按真实慢查询加索引；pkg 迁移只建默认索引，**手工索引不导出**，迁移后按索引清单重建。
- `CREATE INDEX CONCURRENTLY` 仍需评估锁与空间；不凭猜测建索引。

### 5.6 数据模型与一致性

- `GdmpTableMigrate` 自动对齐实体；手工改表可能冲突；`value too long 128` → `app_to_logon_pic varchar(4000)`（审批+备份）。
- 跨库约束：表名长度、名称不以数字开头、主键类型、MongoDB 无 SQL 等（见 `references/datasource-management.md`）。
- 一致性问题单独制定数据修复方案；不与应用回滚合并。

### 5.7 数据迁移

- `examples/migration-safety-checklist.md`；`references/migration-guide.md` 两条路径（应用配置 pkg vs 业务数据）。
- 导出期间禁止外部用户访问源应用；导入顺序先应用配置后业务数据；`DataModelUtils.exportCIData/importCIData`。

## 6 操作命令

- 本手册仅提供只读诊断；任何变更须审批后按 `database-maintenance.md` 逐条干跑。
- 备份优先于改动；`pg_dump`/`mongodump` 产物 SHA256 记录。

## 7 预期结果

- 健康检查通过；慢查询已定位；锁/长事务已判断；索引/数据模型问题已归类；PENDING 项明确。

## 8 成功判据

- [ ] 健康 + 性能 + 锁 + 事务 + 索引 + 模型 + 一致性七维有证据。
- [ ] 任何变更有审批/备份/dry-run/回滚；DB 与应用分开。
- [ ] 未用文档示例值代替现场值。

## 9 故障处理

| 现象 | 根因（证据） | 处置 |
|---|---|---|
| 连接池耗尽 | maxActive 满 / DB 连接上限 / 长事务占用 | 定位持有连接来源；扩池须先确认 DB 上限；杀事务须审批 |
| 慢查询突增 | 数据量增长 / 索引失效 / 锁 / 统计信息陈旧 | 看 EXPLAIN + 锁；按证据加索引或改查询；不硬上 |
| 锁等待 | 长事务 / 热点行 / DDL | 找到阻塞 pid，评估取消/终止；避免重复重启 |
| `relation already exists` / 启动 255 | `GdmpTableMigrate` 中间态 / 手工改表 | 停止反复重启，单独 DB 方案 |
| `value too long 128` | `app_to_logon_pic` 长度 | 审批扩列 `varchar(4000)` + 备份后重导 |
| 磁盘 / WAL 增长 | 备份保留 / 长事务 / 临时文件 | 清理需审批；勿 `find | xargs rm -rf` 未备份 |

## 10 回滚

- DB 回退使用升级前备份（`pg_dump`/`mongodump`/`exportCIData` + 应用配置 pkg）；恢复命令按现场备份格式确定（PENDING）。
- 与应用回退分别预案；不得默认互逆；已写入数据的修复另行评估。

## 11 记录和验证

- 记录：SQL、EXPLAIN 摘要、连接/锁/事务证据、备份、审批、操作、验证、遗留 PENDING。
- 占位符 `<DB_NAME>` `<SCHEMA>` `<TABLE>` `<PID>` `<QUERY_ID>` 取现场台账；不写密码。
- 证据缺口：现场慢查询、真实索引、DB 恢复具体命令、容量基线 → PENDING / NOT_TESTED。
