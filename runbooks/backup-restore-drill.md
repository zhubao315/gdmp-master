# 备份恢复演练 Runbook（DR Drill + 恢复验证）

> GDMP 运维**知识包**；无 AI Skill Runtime。生产默认只读；恢复演练为 HIGH 变更：审批 + 测试环境 + 保留现场快照 + dry-run + 独立回滚。
> **备份成功 ≠ 恢复成功**；只有恢复演练 + 恢复验证通过才可声称恢复能力。

## 1 适用版本

- GDMP 平台坐标 commit `31e1f537…`；知识包 `gdmp-master`；具体版本 PENDING。
- 备份对象与方式见 `references/backup-restore.md`、`examples/backup-dr-plan.md`；DB 细节见 `runbooks/database-maintenance.md`。

## 2 适用环境

- 授权测试/演练实例（无业务写入）；不得用生产环境演练；源与目标隔离；License 机器码约束（恢复到原机器或授权迁移）。
- 工具：`pg_dump`/`pg_restore`、`mongodump`/`mongorestore`、应用配置 pkg、`DataModelUtils`、SHA256（PENDING 现场确认）。

## 3 风险分级

- **HIGH（不可逆）**：删卷、DROP、删账号、覆盖生产数据；恢复到生产实例。须审批 + 备份 + 窗口。
- **HIGH（可用性）**：恢复期间服务停机；流程在途实例处理。
- **MEDIUM**：测试环境恢复、配置只读核对。

## 4 前置条件

- 审批单、变更窗口、备份清单（路径 + SHA256 + 时间）、现场快照、恢复手册、责任人与复核人。
- 备份可校验（`scripts/backup/verify.py` 校验清单）；恢复命令细节 PENDING 时不得自造，申请厂商方案。
- RPO/RTO 目标（ASSUMED，须业务确认）。

## 5 诊断步骤（只读先行）

- 列出备份内容与完整性；核对备份时间与"备份成功"记录；确认备份是否含应用 + 配置 + DB + 工作流 + 文件五项。
- 备份"存在"不等于"可恢复"；备份"校验通过"不等于"恢复验证通过"。

## 6 操作命令

```bash
# 模板；占位符来自现场台账；仅测试环境
sha256sum <BACKUP_FILE>                                  # 介质完整性
pg_dump -h <DB_HOST> -U <DB_USER> -d <DB_NAME> ...       # 备份（口令不写入，用受控 env）
pg_restore ...                                           # 恢复（命令按现场备份格式确定 PENDING）
```
- 应用恢复：恢复 `application-default.properties`（含 `db.type`/`druid.*`/`jms.url`）、pkg、组件、`webapps/ROOT`、`setenv.sh`、`server.xml`、License；重启后看启动日志。
- 不得硬编码密码；不得使用 `find /data/backup/* -mtime +5 | xargs rm -rf` 未备份清理。

## 7 预期结果

- 备份可校验；恢复后应用可用；数据/配置/流程/权限与备份时点一致；错误码正常。

## 8 成功判据

- [ ] 备份成功 **与** 恢复成功分别记录。
- [ ] 恢复验证：登录、关键应用、组件、流程、权限、报表、附件、历史应用、错误码。
- [ ] RPO/RTO 有实测值或明确 NOT_TESTED；改进项有 owner。

## 9 故障处理

| 现象 | 根因（证据） | 处置 |
|---|---|---|
| 备份文件校验失败 | 备份损坏/不完整/路径不符 | 重新备份；NO-GO |
| `relation already exists` / 启动 255 | 恢复到中间态 schema | 停止反复重启，单独 DB 方案；按部署文档"重置 schema 干净迁移" |
| `value too long 128` | `app_to_logon_pic` 长度 | 审批扩 `varchar(4000)` + 重导 pkg |
| License 8001 | 机器码绑定不匹配 | 恢复原机器码/按授权迁移，审批 |
| 应用恢复但数据不一致 | 恢复顺序/备份时点 | 停止，单独评估 DB，不做盲目覆盖 |
| 具体恢复命令缺失 | 文档未提供→PENDING | 申请厂商方案，禁止自造 SQL |

## 10 回滚

- 演练环境：销毁演练实例或恢复演练前快照；不影响生产。
- 已在生产执行恢复时：用同一份备份的**另一个副本**重新恢复；每次校验介质；无多副本则停止上报。

## 11 记录和验证

- 记录：备份范围、时间、SHA256、恢复范围、实际 RPO/RTO、验证结果、偏差、改进项、审批。
- 占位符 `<BACKUP_FILE>` `<DB_HOST>` `<DB_USER>` `<DB_NAME>` `<CONTAINER_NAME>` 取现场台账；不写密码。
- 证据缺口：恢复命令细节、现场备份任务、RPO/RTO 目标 → PENDING / NOT_TESTED。
