# 工程审计报告（Stage 1，2026-12-07）

> 审计对象：本仓库 `main` HEAD `2d120c5b3afa4ec151fbe656c399c362546a5a1c`（与远端一致）。
> 方法：读取全部 63 个 tracked 文件（含 audit/references/runbooks/scripts/tests/deploy/bin/dist/workflow）。审计为静态只读，未连接产品实例、未执行生产操作。
> 决定性事实必须保留：GDMP 无原生 AI Agent/Skill Runtime（`audit/gdmp-skill-runtime-audit.md`），本包是版本化运维知识包，`ai_execution: not_enabled`。

## 1. 仓库文件清单（已验证）

| 目录/文件 | 数量 | 职责 |
|---|---|---|
| `SKILL.md`, `README.md`, `manifest.yaml`, `VERSION`, `CHANGELOG.md`, `package.json`, `LICENSE`, `install-verification.md`, `.gitignore` | 9 | 入口、元数据、安装验证记录 |
| `audit/` | 8 | 平台/架构/模块/服务/资源/数据/Skill Runtime/风险审计 |
| `references/` | 18 | 架构、应用、设计器、组件、工作流、数据源、数据库、权限、性能、排障、升级、迁移、备份、安全 |
| `runbooks/` | 11 | 标准操作流程（均 11 节） |
| `scripts/` | 4 | DB 检查占位、资源采集、端点探测、结构校验 |
| `tests/` | 4 | 结构测试、兼容性测试、安全用例、场景用例 |
| `deploy/`, `bin/`, `dist/` | 3+1+4 | 知识包安装/卸载/验证、npm 安装器、发布产物 |
| `.github/workflows/test.yml` | 1 | CI |

## 2. 现有架构图（已验证：仓库内无独立架构图文件）

事实分散在 `audit/gdmp-architecture.md`、`audit/gdmp-services.md`、`references/platform-architecture.md`、`references/deployment-architecture.md`：

```
Linux/Windows 宿主机
  ├─ Tomcat 9 + JDK8 容器 (app 8080-8089 ↔ 外网 3280-3289)
  │    └─ webapps/ROOT (WAR: AI_ROOT_20260902 / AI_ROOT_20261117)
  │         ├─ application-default.properties (db.type/druid.*/jms.url 必填)
  │         ├─ 应用/设计器/组件/工作流/数据管理（文档描述，运行时待确认）
  │         └─ 无 AI Agent / Skill 加载器（WAR 实测无 ai-agent/mcp/skill/llm/vector/embedding）
  └─ PostgreSQL 16.16 容器 (5432-5441; 卷 gdmp_pg2/gdmp_pg3)
       └─ 业务数据 + 应用元数据 + 流程状态（DB 与应用回滚不可互逆）
```
> 缺口：无版本化架构图源文件；建议新增 Mermaid 图并明确"无 Skill Runtime"边界。

## 3. 功能模块清单（已验证）

审计 8 · 参考 18 · Runbook 11 · 脚本 4 · 测试 2 个可执行 + 2 个用例表 · 部署脚本 3 · 安装器 1 · 发布产物 4 · CI 1。
已覆盖：平台架构、应用生命周期、设计器、组件、工作流、数据源、数据库、集成接口（文档级）、权限、升级兼容、备份恢复、安全、性能、排障。
未覆盖（任务书要求）：应用资产清单、应用依赖关系、应用健康度、发布风险评估、升级兼容性报告（结构化）、数据库变更安全检查清单、GO/NO-GO 升级决策机制、统一证据/审批/验证/发布标准。

## 4. 重复内容与职责重叠（已验证）

| 位置 | 现象 | 建议 |
|---|---|---|
| `audit/gdmp-platform-audit.md` / `gdmp-architecture.md` / `gdmp-data-architecture.md` vs `references/platform-architecture.md` / `deployment-architecture.md` / `database-operations.md` | 架构与栈事实双写 | audit 保留证据，references 写方法与边界并链接 |
| `references/upgrade-guide.md` / `migration-guide.md` vs `runbooks/upgrade.md` / `rollback.md` | 升级步骤和风险重复 | reference 保留背景，runbook 保留执行与记录 |
| 每篇 reference 前言重复"知识包性质/变更基线/证据来源"四行 | 18 篇重复同一模板 | 抽取到统一标准文件，reference 只写模块特有边界 |
| `dist/SKILL.md`、`dist/manifest.yaml` 与根目录同名文件逐字节相同 | 无 CI 同步检查 | 增加同步校验并纳入全包 SHA256 |

## 5. 关键设计缺陷（证据 → 建议）

1. **兼容性测试空断言**：`tests/compatibility/test_compatibility.py:5-8` 只打印声明值并 `exit(0)`，未检查任何兼容性。→ 改为输出 `NOT_TESTED/BLOCKED`，并在有现场证据时才断言。
2. **结构测试缺少 description 校验**：`tests/structure/test_structure.py:14-17` 只校验 name，而 `scripts/validate-skill/validate.py:13` 校验 description；两项测试口径不一致。→ 统一由验证框架提供单一实现。
3. **安装目录文档与代码不一致**：`SKILL.md:60` 写默认 `/oc/gdmp-site/gdmp-master/.installed/<version>`，`deploy/install.sh:5` 实际用 `$ROOT/.installed`。→ 统一为相对仓库的 `GDMP_KNOWLEDGE_HOME` 并可覆盖。
4. **卸载缺少护栏**：`deploy/uninstall.sh:6` `rm -rf "$HOME_DIR/$VER"` 未校验 `GDMP_KNOWLEDGE_HOME` 与 VERSION 内容；若环境变量误设可能删除非预期目录。→ 校验绝对路径、版本格式、目标必须含 registry 标记后才删除，并支持 `--dry-run`。
5. **完整性覆盖不足**：`deploy/install.sh:9` 仅校验 `dist/SHA256SUMS` 三项；`deploy/verify-install.sh:8` 仅比对 `SKILL.md`。→ 全包清单 + 逐文件读回比对。
6. **缺失文件引用**：`references/backup-restore.md:21`、`runbooks/database-maintenance.md:14-15` 引用 `/app/scripts/sqlbak.sh`、`backup_pg.sh`、`backup_pg_dev_8081.sh`（产物环境路径，仓库内不存在）；`runbooks/install.md:11`、`deploy.md:10` 引用外部本地路径 `/oc/.opencode/skills/private-cloud-deploy/SKILL.md`。→ 链接检查区分"仓库内引用（须存在）"与"外部证据引用（NOT_TESTED）"，并在文档中标注来源。
7. **端点探测硬编码内网地址并使用 `curl -k`**：`scripts/collect-service-status/collect.py:6,9-11`。→ 地址改为环境变量/参数，默认校验证书；`HTTP 200` 只表示可达，需在输出中保留现有说明。
8. **Python 脚本 `shell=True`**：`scripts/collect-resources/collect.py:5`、`scripts/collect-service-status/collect.py:6`。→ 改参数列表形式。
9. **CI 覆盖不足**：`.github/workflows/test.yml:13-15` 仅 validate/structure/npm install；无链接、敏感信息、SHA256、安装卸载、高风险拦截测试。→ 分阶段补齐。
10. **元数据漂移**：`manifest.yaml:20` commit `3b592e9…` 与 HEAD `2d120c5…` 不一致；`CHANGELOG.md` 止于 1.0.0。→ 发布时同步。
11. **无技能包升级/回滚规范**：知识包安装可覆盖 `.installed/<version>`，但未定义升级兼容与回滚。→ 增加 Release Governance。
12. **无统一风险分类/审批门禁结构**：R1-R7 散落在 audit 与各文档，人工审批仅以文字描述。→ 结构化风险分级与审批矩阵。

## 6. 安全风险（已验证）

| 风险 | 证据 | 等级 | 建议 |
|---|---|---|---|
| 生产拓扑外泄：内网/公网 IP、端口、WAR 路径、MAC 地址、容器名写入公开文档 | `SKILL.md:3,14-16`；`manifest.yaml:6-10`；`audit/gdmp-*.md`；`runbooks/rollback.md:6-7,9` | 高 | 新增文档只写占位符与取值来源；既有内容保留但标注为历史证据，后续版本考虑脱敏 |
| 破坏性命令示例 | `runbooks/database-maintenance.md:15` `find /data/backup/* -mtime +5 | xargs rm -rf`；`runbooks/rollback.md:6` `docker rm -f` | 高 | 统一增加"审批 + 备份 + dry-run + 二次确认"门禁标记，禁止自动执行 |
| 数据库维护 SQL 示例（删除记录/改表） | `references/component-management.md:12`；`references/database-operations.md:2,5`；`references/permission-management.md:3` | 中 | 标注为需审批的高风险操作，不在自动化脚本中执行 |
| 端点探测使用 `curl -k` | `scripts/collect-service-status/collect.py:6` | 中 | 默认校验证书 |
| 无密钥扫描 CI | `.github/workflows/test.yml` 全文 | 中 | 增加扫描作业 |
| 无 AI 执行能力被误传 | 已正确声明，但需防止后续修改破坏 | 高 | CI 增加硬性断言：`native_skill_runtime: false`、`ai_execution: not_enabled` |

## 7. 文档与实现不一致（已验证）

| # | 文档 | 实现/事实 | 建议 |
|---|---|---|---|
| 1 | `SKILL.md:60` 默认安装根 `/oc/gdmp-site/...` | `deploy/install.sh:5` 为 `$ROOT/.installed` | 统一 |
| 2 | `manifest.yaml:20` commit `3b592e9…` | HEAD `2d120c5…` | 发布时同步并标明审计时点 |
| 3 | `install-verification.md:16-17` "结构/场景/兼容/安全测试齐全" | 场景 16 项全部"待执行"，兼容为空断言 | 区分自动检查与人工用例 |
| 4 | `README.md:37` "18 references + 11 runbooks（11 节结构）" | 实际 18/11，runbook 均 11 个 `##` 节 | 一致；但需在标准中固化 11 节结构 |
| 5 | `tests/structure` 与 `validate.py` 对 description 的要求不一致 | 见缺陷 2 | 统一 |

## 8. 测试覆盖缺口（对照任务书 14 项）

与 ai-agent-master 相同：仅 frontmatter/结构自动检查实际有效；兼容性为空断言；链接、引用完整性（除 SKILL.md）、runbook 章节、ShellCheck、敏感信息、URL、安装升级卸载、SHA256、Windows/Linux、高风险拦截、路由触发、真实场景均未自动化。注意本包**不适用** Agent 路由与真实 AI 执行测试，应标记 `NOT_APPLICABLE` 而非伪造 PASS。

## 9. 版本与兼容性风险（已验证）

- 版本出现在 `VERSION`、`manifest.yaml:2`、`package.json:3`、`dist/VERSION`、`dist/manifest.yaml:2`；CI 未校验 dist。
- `compatibility.supported_versions: "待确认（仅依据 2026-09-02 commit 的文档与 WAR）"` 非结构化，无平台版本 × 知识包版本矩阵。
- 知识包版本独立于平台版本；`ai_execution: not_enabled` 必须在升级后保持。
- git tag `skill-v1.0.0` 保留历史资产，升级不得改写。

## 10. 修改优先级（供 Stage 2-6 执行）

P0：保留"无 Skill Runtime"硬断言、统一证据状态与审批门禁、修空断言、修卸载护栏与 TLS、CI 静态检查。
P1：结构化应用资产/依赖/健康/发布风险/升级兼容报告/DB 变更安全检查/GO-NO-GO；全包 SHA256 与安装读回验证。
P2：架构图、元数据同步、版本矩阵与 Release Notes。
