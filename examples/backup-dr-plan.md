# 模板：Backup & Disaster Recovery Plan（备份恢复 + 灾备）

> 状态：模板；无生产授权，演练结果 `NOT_TESTED`。契约：`schemas/artifacts.schema.json#/$defs/backupVerification`。
> **备份成功 ≠ 恢复成功**：只有恢复演练 + 恢复验证通过才可声称恢复能力。

## 备份对象

| 对象 | 方式（文档示例/建议） | 频率 | 保留 | 状态 |
|---|---|---|---|---|
| PostgreSQL 主库 | `pg_dump` + 压缩；容器卷备份 | 每日 + 变更前 | 按合规 | PENDING |
| MongoDB（如现场使用） | `mongodump` | 每日 | 按合规 | PENDING |
| 应用配置 | `application-default.properties` 等受控副本 + `.bak` | 每次变更前 | 历史保留 | PENDING |
| 应用资产 | 业务应用中心备份 / pkg 包 | 每次发布前 | 历史保留 | PENDING |
| 工作流定义 | 流程定义 pkg + 版本记录；`DataModelUtils.exportCIData` | 每次发布前 | 历史保留 | PENDING |
| 文件与附件 | `webapps/ROOT` 静态 + `file.storage` / fastDFS | 每日 | 按合规 | PENDING |
| License / 平台目录 | `/root/.gdmp/license.key`（受控，不外传） | 安装/机器码变更时 | 历史保留 | PENDING |

> 注意文档示例与现场版本差异（如 `pdumpath` 示例 pg14 vs 现场 pg16）→ PENDING，以现场为准。
> 自动化校验：`scripts/backup/verify.py`（校验备份清单 SHA256，不触碰数据库）。

## 恢复步骤（分开制定）

- **应用恢复**：应用配置 pkg + 组件包 + `webapps/ROOT` + 配置文件 + License；再启动 Tomcat；日志 `Start GDMP server sucessfully` / `Started GDMPServer`。
- **数据库恢复**：`pg_restore`/`psql` 或 `mongorestore`（按备份格式确定 PENDING）；先应用配置数据再业务数据（迁移场景）；恢复后核对 `GdmpTableMigrate` 启动对齐、索引重建、`t_sys_config.app_to_logon_pic`、流程实例。
- **工作流恢复**：流程定义 + 在途实例；队列消息处置需审批；不得默认应用恢复即流程数据恢复。

## RPO / RTO

| 指标 | 目标值 | 依据 | 状态 |
|---|---|---|---|
| RPO（最大可接受数据丢失） | `<目标，如 24h>`（ASSUMED，须业务确认） | 备份频率 + 现场策略 | NOT_TESTED |
| RTO（最大可接受恢复时间） | `<目标，如 4h>`（ASSUMED） | 恢复演练实测 | NOT_TESTED |
| 恢复验证时间 | `<...>` | 演练记录 | NOT_TESTED |

## 恢复演练与验证

1. 测试环境、无业务写入；保留现场快照；审批 + dry-run。
2. 从备份恢复应用 + DB + 工作流 + 文件；SHA256 校验介质。
3. **恢复验证**（不是备份校验）：登录、关键应用、组件、流程、权限、报表、附件、`currentSysTime`、错误码、历史应用兼容。
4. 记录实际 RPO/RTO、偏差、改进项；任何未验证项 `NOT_TESTED`。
5. `runbooks/backup-restore-drill.md` 执行。

## 灾备

- 单机/双机/集群冗余；异地/第二副本备份；故障切换演练；共享依赖（DB、MQ、Hazelcast、文件存储）恢复顺序。
- 不得把知识包安装当 GDMP 灾备；不得假设 DB 回滚与应用回滚互逆。
