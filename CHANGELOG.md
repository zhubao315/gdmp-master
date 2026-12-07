# Changelog

## 2.0.0 (2026-12-07)

- MAJOR：SKILL.md 收敛为路由入口（61 行）；新增 `skills/` 八张模块卡。
- 八模块工程治理：Platform Architecture、Application Lifecycle、Designer & Component、Workflow Engineering、Data Engineering、Integration Engineering、Upgrade Compatibility、Backup & DR。
- 四个关键模板：Application Inventory、Component Registry、Compatibility Matrix、Migration Safety Checklist + Change Record；变更管理八字段。
- 新增 `schemas/`（九类产物契约）、`examples/`（脱敏报告/模板 + Compatibility Report + Backup & DR）。
- 新增 runbook：`workflow-engineering`、`database-engineering`、`integration-recovery`、`simulation-scenarios`（10 场景五段式，全部 NOT_TESTED）、`backup-restore-drill`；`application-release-standard`、`component-lifecycle` references。
- 新增 GDMP 完整架构报告 + 版本差异；`GdmpTableMigrate` / `relation already exists` / `value too long 128` 等已知现象保留证据。
- 自动化检查脚本：`platform_baseline/collect.py`、`templates/check.py`、`db_health/collect.py`、`compat/check.py`、`backup/verify.py`、`schemas/validate_artifacts.py`。
- 验证框架由 14 项扩展到 21 项；CI 增加硬性断言、模板、schema、场景、备份、兼容门禁。
- 硬性保持 `native_skill_runtime: false`、`ai_execution: not_enabled`；新增 `releases/v1.1.0/` 归档。
- 已知限制不变：无后台/SSH/DB 凭据；无源码；DB 恢复具体命令 PENDING；场景全部 NOT_TESTED。

## 1.1.0 (2026-12-07)

- 新增 `ENGINEERING_STANDARDS.md`：六态证据账本、FDE 上下文、11 节 Runbook Schema、风险分类、人工审批、兼容性矩阵、验证框架、发布治理；硬性保持 `native_skill_runtime: false`、`ai_execution: not_enabled`。
- 新增 `CAPABILITY_MATRIX.md` 与应用治理（资产清单/依赖/健康度/发布风险/升级兼容报告/GO-NO-GO）、数据库变更安全检查、集成工程、`runbooks/upgrade-decision.md`。
- 统一验证框架 `scripts/validate-skill/validate.py`：14 项检查；AI 路由测试标记 NOT_APPLICABLE，场景测试 NOT_TESTED；替换兼容性空断言。
- 安全加固：默认校验 TLS、端点可配置、知识包安装全包 SHA256 与逐文件读回、卸载路径护栏与 `--dry-run`。
- 新增 `releases/v1.0.0/` 归档（取自 tag `skill-v1.0.0`），历史发布资产不改写。
- CI 扩展为验证框架 + 兼容性 + 结构 + ShellCheck + SHA256 + 知识包安装/卸载。
- 已知限制保持不变：无后台/宿主机/DB 凭据，运行时与容量项 PENDING；文档未提供 DB 恢复具体命令。

## 1.0.0 (2026-11-24)

- Phase 1 真实审计（8 份报告）：9191 为文档站、产品实例 192.168.1.32:8080 / 219.142.87.231:3280、远端仓库仅文档源码。
- 决定性结论：GDMP 无 AI Agent/Skill 运行时；本技能按「版本化运维知识包」形态设计，AI 执行标注为 not_enabled。
- 建立 SKILL.md / manifest / 安装校验脚本 / 测试 / 文档仓库侧 CI。
- 参考与 runbook 仅依据已验证证据编写，未验证项标注待确认。
