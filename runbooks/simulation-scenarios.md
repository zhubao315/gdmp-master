# 十大模拟场景故障诊断 Runbook

> GDMP 运维**知识包**；无 AI Skill Runtime。全部场景 `NOT_TESTED`：无生产授权，不得伪造。
> 模拟场景**仅在授权测试环境或模拟数据下**进行；须审批 + 备份 + dry-run + 回退点；不得在生产注入。
> 变更记录用 `examples/change-record.md`；场景契约 `schemas/artifacts.schema.json#/$defs/scenarioResult`。

## 1 适用版本

- GDMP 平台坐标 commit `31e1f537…`；知识包 `gdmp-master`；具体版本 PENDING。

## 2 适用环境

- 授权测试/演练实例（隔离，无业务写入）；工具：`runbooks/health-check.md`、`workflow-diagnosis.md`、`database-engineering.md`、`application-publish.md`、`upgrade-decision.md`、`backup-restore-drill.md`。

## 3 风险分级

- 场景注入为 HIGH/MEDIUM；只在测试环境；生产只做只读取证。恢复动作按各场景门禁。

## 4 前置条件

- 审批、备份、回退点、监控基线、测试账号（受控，不回显）、现场台账占位符。

## 5 诊断步骤（只读先行）

- 每场景先收集事实（探针/日志/状态/DB 只读），再定位，再恢复；证据状态六态标注。

## 6 操作命令（九→十场景详见下表；本节列模板命令）

```bash
# 只读取证模板（占位符取现场台账）
curl -sS http://<宿主机IP>:<APP_PORT>/cms/v1/system/logo/currentSysTime
docker ps --format '{{.Names}}\t{{.Image}}\t{{.Status}}' | grep gdmp
docker logs <容器名> 2>&1 | grep -E "Start failed|Caused by|Started GDMPServer" | tail -30
sha256sum <PKG_OR_WAR_PATH>
```
- 不在本 runbook 提供会改生产数据的命令；恢复命令按对应 runbook 逐条干跑。

## 7 预期结果

- 每场景的"预期检测"与实际一致；恢复后验收通过；无未审批变更。

## 8 成功判据

- [ ] 十场景各有证据与结论；未执行项 `NOT_TESTED`；不得批量标 PASS。

## 9 故障处理

- 场景恢复受阻 → 停止，上报 owner，不做破坏性尝试。

## 10 回滚

- 按各场景恢复/回滚步骤；应用与 DB 分开；无备份不可逆。

## 11 记录和验证

- 用 `examples/change-record.md` 记录原因/影响/风险/审批/备份/预演/执行/回滚；场景状态表见 `tests/scenarios/simulation-cases.md`。

---

## 十场景详表（全部 NOT_TESTED）

| ID | 场景 | 模拟 / 故障注入（测试环境） | 预期检测结果 | 诊断过程 | 恢复方法 | 验收证据 |
|---|---|---|---|---|---|---|
| SC-01 | GDMP 服务不可用 | 停止测试容器或阻断应用端口 | HTTP 探针失败、`currentSysTime` 失败、登录不可用 | 容器状态、`Caused by`、配置完整性（`db.type`/`druid.*`/`jms.url`）、磁盘/内存、LB | 重启；核对配置并用 `.bak` 模板补全；恢复备份（须审批） | `Server startup`/`Started GDMPServer`、无新 `Caused by`、健康检查、登录、`currentSysTime` 200、错误码 1000 |
| SC-02 | 数据库连接池耗尽 | 测试实例用慢查询/长事务占满 `maxActive` | Druid waiting、获取连接超时、应用报错 | `pg_stat_activity`、`pg_locks`、长事务、慢查询、`maxActive` vs `max_connections`、Druid 指标 | 经审批取消/终止；修复泄漏；基于证据调池；必要时重启应用 | active/waiting 恢复、无超时、抽样查询与应用成功 |
| SC-03 | 工作流执行异常 | 测试流程触发失败节点或 JMS 不可用 | 实例卡点/异常、任务未完成 | 节点、`Caused by`、Quartz、MQ 深度、权限、数据条件、版本兼容 | 修正后按业务规则重试/转办/回退/补偿（审批） | 流程完成、无重复副作用、相关留痕完整 |
| SC-04 | 应用发布失败 | 测试环境发布损坏 pkg/缺组件/字段超长 | 发布报错、应用不可用或样式异常 | `Caused by`、pkg SHA256、组件依赖、`value too long 128`、权限、`GdmpTableMigrate` | 修 pkg/组件、备份、重发；回退应用版本（与 DB 分开）；扩列 `app_to_logon_pic`（审批+备份） | 页面渲染、组件、流程、权限、报表/附件；DB 检查单独记录 |
| SC-05 | 组件版本冲突 | 测试环境安装不兼容自定义组件版本 | 组件加载失败、显示异常、依赖应用报错 | 组件版本、依赖、平台坐标、缓存、`t_gdmp_file_item` 冲突、`t_icon` | 卸载/恢复兼容版本；主键冲突 SQL（审批+备份+WHERE 核对）；清缓存/重启 | 组件 + 依赖应用正常；兼容性矩阵更新；元数据与包分别验证 |
| SC-06 | 数据源配置错误 | 测试环境配置错误 host/port/账号归属/schema/driver 或只读 | 测试连接失败、查询错误、应用取数失败 | type/driver/url/schema/权限（**不回显密码**）、数据源 vs 主库分层 | 修正配置；测试连接；抽样查询；回滚 | 测试连接 + 抽样查询 + 应用调用成功；凭据未泄露 |
| SC-07 | SQL 性能下降 | 测试环境加慢查询/数据量 | P95/P99 上升、DB 负载升高 | 慢查询、`EXPLAIN`、锁、磁盘、统计信息、连接池、应用 N+1 | 改查询、加索引（审批+备份+测试）、更新统计（审批）、扩容（审批）；不硬上 | 性能改善且结果正确；EXPLAIN 前后对比；无全表扫描遗漏 |
| SC-08 | 历史应用升级兼容检查失败 | 测试环境升级后历史应用/组件/流程检查失败 | 兼容性报告 FAIL；历史应用异常 | 具体 check 域（应用/组件/流程/数据模型/权限）、版本差异、手工索引/改表 | 在测试环境修复应用/组件/流程迁移 + 备份；不满足 → `NO-GO` | `examples/compatibility-report.md` 十域证据；重新生成 Compatibility Report = GO |
| SC-09 | 数据库升级后应用回滚 | 测试环境 DB 迁移后尝试仅回滚应用 | `relation already exists`、旧代码无法读新 schema、启动失败 | schema 差异、应用版本、`GdmpTableMigrate`、在途流程、备份时点 | **不**仅回滚应用；恢复 DB 备份（分别预案）或向前修复；先停写；禁止猜测 DROP/DELETE | 应用与 DB 分别验收；明确数据舍弃评估；无未审批不可逆操作 |
| SC-10 | 数据库备份恢复演练 | 测试环境备份→恢复→验证 | 备份校验 PASS；恢复验证逐项执行 | 备份是否含应用/配置/DB/工作流/文件；SHA256；恢复顺序；索引；`app_to_logon_pic`；流程实例 | 按 `runbooks/backup-restore-drill.md` 恢复 + 验证；修补缺失项 | `backup_status=PASS` **与** `restore_status=PASS` 分别记录；RPO/RTO 实测或 NOT_TESTED；`scripts/backup/verify.py` |
