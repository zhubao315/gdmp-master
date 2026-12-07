# 升级 GO / NO-GO 决策（应用 / 数据 / 兼容性分审）

> GDMP 运维**知识包**流程文档；GDMP 无 AI Agent/Skill 运行时（见 `audit/gdmp-skill-runtime-audit.md`），本包不被 AI 自动加载执行。
> 生产默认只读；决策本身为只读活动，但任一前置项缺失时必须报告 NO-GO / 受阻，不得推动变更。
> 证据状态：VERIFIED / CODE_DERIVED / DOCUMENTED / ASSUMED / PENDING / NOT_APPLICABLE。

## 1 适用版本

- 知识包 `gdmp-master 2.0.0`（发布时以 VERSION/manifest 为准）；平台坐标以 commit-hash + 现场台账标识（当前观测 `31e1f537…`，2026-09-02）。
- 适用：平台升级、WAR 替换、跨库迁移前的决策；不适用：知识包自身版本升级（按 `deploy/install.sh` 与 Release Notes）与 AI 执行（NOT_APPLICABLE）。

## 2 适用环境

- 决策输入来自：应用资产清单、依赖关系、健康度、发布风险评估、升级兼容性报告（模板见 `references/application-governance.md`）。
- 数据库检查清单见 `references/database-change-safety.md`；集成依赖见 `references/integration-engineering.md`。
- 无后台/DB/宿主机凭据时，相关输入保持 PENDING，本决策只能输出"受阻"。

## 3 风险分级

- **HIGH（R6）**：历史应用/组件/流程/数据模型兼容性未验证 → NO-GO。
- **HIGH（R7）**：DB 与应用回滚不互逆；缺任一侧备份 → NO-GO。
- **HIGH（R5）**：`application-default.properties` 缺 `db.type`/`druid.*`/`jms.url` 会导致 ROOT 启动失败。
- **HIGH（不可逆）**：删卷、`DROP`/`DELETE`、清 MQ 队列、删账号重建 → 须审批 + 备份 + dry-run。
- **LOW（只读）**：本决策的取证与评分，不改变生产状态。

## 4 前置条件

- 变更单号、窗口、审批人、执行人与复核人（角色，不写凭据）。
- 应用 + 配置 + 数据库三项备份的路径、时间与 SHA256 可校验。
- 测试/UAT 环境已用目标 WAR 完成关键应用、组件、流程、登录/报表/附件冒烟，证据归档。
- 应用与 DB 回退点各自可用；至少完成一次回退演练或明确记录 NOT_TESTED。
- `native_skill_runtime: false`、`ai_execution: not_enabled` 未被破坏（硬性断言）。

## 5 诊断步骤（只读先行）

```bash
# 只读示例（以现场台账替换占位符；不得输出密码）
curl -sS http://<宿主机IP>:<APP_PORT>/cms/v1/system/logo/currentSysTime
sha256sum <WAR_PATH> <CONFIG_BACKUP_PATH> <DB_BACKUP_PATH>
docker ps --format '{{.Names}}\t{{.Image}}\t{{.Status}}' | grep gdmp
```
- 核对观测 commit、介质 SHA256、备份清单、错误码与队列深度；逐项写入兼容性报告。
- 任何 PENDING 项不得以"通常没问题"替代。

## 6 操作命令

- 本 runbook **不执行**升级/回滚；只输出决策记录。
- 相关执行 runbook：`runbooks/upgrade.md`、`runbooks/application-publish.md`、`runbooks/rollback.md`、`runbooks/workflow-diagnosis.md`、`runbooks/database-maintenance.md`。
- 决策通过后，按对应 runbook 逐条执行，且每条写回操作记录。

## 7 预期结果

- 决策结论为 `GO` / `NO-GO` / `受阻` 之一，并附理由与未关闭项清单。
- 所有输入项有证据状态；不存在把静态检查 PASS 写成业务验证 PASS 的情况。
- 明确区分"知识包已安装"与"AI 执行未启用"。

## 8 成功判据

- GO：无未关闭 HIGH 项；备份可校验；测试环境冒烟通过；审批与窗口齐全；应用/DB 回退点独立可用。
- NO-GO：任一 HIGH 项未关闭、备份缺失、兼容性未验证、无审批或回退点缺失。
- 受阻：缺凭据/授权导致关键项 PENDING，不得降级为 GO。

## 9 故障处理

| 现象 | 根因（证据） | 处置 |
|---|---|---|
| 测试环境 `relation already exists` / exit 255 | `GdmpTableMigrate` 中间态库（见 `references/database-operations.md`） | NO-GO，先修库再重验 |
| `值太长了(128)` | `app_to_logon_pic` 长度不足 | 按 `references/database-change-safety.md` 审批扩列后重验 |
| 历史流程/组件在测试环境异常 | R6 兼容性风险 | NO-GO，逐项修复并留证 |
| 备份无法校验 | 介质损坏或路径不符 | NO-GO，重新备份 |
| 缺后台/DB 凭据 | R4 | 受阻，申请授权，不自行访问 |

## 10 回滚

- 决策为 GO 后若实施失败：按 `runbooks/rollback.md` 分别回退应用与 DB，禁止默认互逆；回退后重新执行本决策流程记录结果。
- 决策为 NO-GO/受阻时不产生变更，无需回滚；保留本决策记录作为审计证据。

## 11 记录和验证

- 记录：决策日期、平台坐标、知识包版本、输入项清单及状态、未关闭 HIGH 项、结论、审批人、复核人、证据路径。
- 占位符取值来源：`<宿主机IP>`/`<APP_PORT>`/`<WAR_PATH>`/`<CONFIG_BACKUP_PATH>`/`<DB_BACKUP_PATH>` 来自现场台账与交付文档。
- 使用的证据状态：VERIFIED / CODE_DERIVED / DOCUMENTED / ASSUMED / PENDING / NOT_APPLICABLE；禁止把 NOT_TESTED 写成 PASS。
- 证据缺口：运行时兼容性、容量基线、DB 恢复命令（文档未提供）→ PENDING / NOT_TESTED。
