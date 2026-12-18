# Release Notes — gdmp-master

## 2.1.0 (2026-12-18)

- 版本类型：MINOR（部署运维知识增量；不新增产品能力声明，AI 执行边界不变）。
- 内容：受限 SSH 部署通道 runbook（`runbooks/secure-deploy-channel.md`）+ IP 派生容器命名规范（`references/container-naming.md`）；两者均基于 192.168.1.3 宿主与 alpine 目标的实测验证（VERIFIED），不含真实凭据。
- 同步：`runbooks/deploy.md` 版本引用与命名规则注记、SKILL.md 触发/路由、CAPABILITY_MATRIX、manifest（版本矩阵 + 结构计数）、CHANGELOG。
- 验证：统一验证框架 21 项 + CI 全套（见 `tests/VALIDATION_REPORT.md` 与 tag `skill-v2.1.0`）。

---

## 2.0.0 (2026-12-07)

- 日期：2026-12-07
- 版本类型：MAJOR（工程结构升级；不新增产品能力声明）
- 定位：Enterprise Low-Code Platform Engineering & Governance
- 历史资产：`releases/v1.0.0/`、`releases/v1.1.0/`；tag `skill-v1.0.0`、`skill-v1.1.0` 保持不变，未改写。

## 变更摘要

1. SKILL.md 收敛为路由入口；新增 `skills/` 八张模块卡；专业知识按需加载。
2. 八个重点升级模块完整化；新增 `references/component-lifecycle.md`、`application-release-standard.md`；扩展 `application-governance.md`、`backup-restore.md`、`database`/`workflow`/`integration`。
3. 四个关键治理模板 + Change Record；`schemas/artifacts.schema.json` 九类契约；`examples/` 脱敏样例与报告。
4. 四份新 runbook + 一份工程手册集：`workflow-engineering`、`database-engineering`、`integration-recovery`、`simulation-scenarios`（10 场景）、`backup-restore-drill`。
5. 自动化检查脚本（只读/离线）+ `scripts/compat/check.py` GO/NO-GO 生成 + `scripts/backup/verify.py`。
6. 验证框架由 14 项扩展至 21 项；CI 硬性断言 + 模板/schema/场景/备份/兼容门禁；知识包打包内容扩展。

## 交付物

见 `RELEASE_PLAN_v2.md` 十二项清单。GDMP 完整架构报告见 `audit/gdmp-architecture-report-v2.md`。

## 兼容性

| 技能版本 | 平台坐标 | 状态 | 说明 |
|---|---|---|---|
| 1.0.0 / 1.1.0 | commit `31e1f537`（2026-09-02） | DOCUMENTED（HTTP 可达；运行时 PENDING） | 历史基线 |
| 2.0.0 | commit `31e1f537`（2026-09-02） | DOCUMENTED | 同一运行基线；仅知识结构与治理工具变化 |
| 任一 | 其它坐标 | PENDING | 禁止高风险操作 |

- 知识包版本独立于平台版本；**GDMP 无 Skill Runtime**，平台是否存在 AI 能力不影响本结论。
- 应用回滚与数据库回滚分离；升级兼容性必须十域检查 + GO/NO-GO，无历史应用验证不得宣布兼容。

## 验证结果

`python3 scripts/validate-skill/validate.py`：**PASS=15 FAIL=0 BLOCKED=3 NOT_TESTED=2 NOT_APPLICABLE=1**（21 项；具体数值见 `tests/VALIDATION_REPORT.md`）。

- 真实通过：frontmatter、manifest（含 `native_skill_runtime:false`/`ai_execution:not_enabled` 硬断言）、五处版本一致（2.0.0）、本地引用、12 个 runbook 章节、全包 SHA256 + dist、高风险门禁、结构、路由精简、四模板 + change record、schema、10 场景、备份成功 vs 恢复成功、变更管理八字段、兼容性矩阵 + checker。
- BLOCKED / NOT_TESTED：shellcheck、历史拓扑复核、明文 http 复核、Windows runner、运行时、场景验收。
- 场景/评测状态一律不伪造；合成数据仅验证工具逻辑。

## 安全审计

| 项 | 状态 | 结论 |
|---|---|---|
| 无 AI 运行时断言 | PASS | CI 每次校验 |
| 凭据传递 | PASS | 环境变量；不落盘；不回显 |
| 卸载/路径护栏 | PASS | 已实现并测试 |
| 高风险操作门禁 | PASS | 审批/备份/dry-run 标记 |
| 生产只读 | PASS | manifest 约束 + runbook 门禁 |
| 敏感信息 | BLOCKED | 历史拓扑需人工复核；新增内容无内网/凭据 |

## 升级与回滚

- 知识包升级：`npm install -g github:zhubao315/gdmp-master#skill-v2.0.0` 或 `bash deploy/install.sh`；先 `sha256sum -c SHA256SUMS`。
- 验证：`bash deploy/verify-install.sh`；`python3 scripts/validate-skill/validate.py`。
- 回滚：`bash deploy/uninstall.sh` 后恢复 `skill-v1.1.0`；或 `skill-v1.0.0`；不改写历史 tag。
- 平台升级/迁移（若在授权环境进行）：走 `runbooks/upgrade-decision.md` GO/NO-GO → `runbooks/upgrade.md` → `runbooks/rollback.md`；DB 与应用分开；备份成功不等于恢复成功。
- 远端发布与 GitHub Release 需 owner 审批执行（本工作未推送）。

## 已知限制（不得宣称已验证）

- 无 GDMP 后台/SSH/DB 授权：运行时能力、容量基线、DB 恢复命令保持 PENDING / NOT_TESTED。
- 无产品后端源码仓库，源码级 Diff/CI 不在此包范围。
- DB 恢复具体命令、Mongo 检查脚本、在途实例策略等 PENDING。
- 10 个模拟场景尚未在测试环境执行；不得伪造生产验证结果。
