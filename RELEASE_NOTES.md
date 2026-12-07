# Release Notes — gdmp-master 1.1.0

- 日期：2026-12-07（SemVer MINOR：新增治理模块与工程能力，不改变"版本化运维知识包"定位）
- 历史版本：`skill-v1.0.0` tag 与 `releases/v1.0.0/` 归档保持不变，未改写。
- 硬性边界：`native_skill_runtime: false`、`ai_execution: not_enabled`，CI 每次断言。

## 变更摘要

1. 工程标准：`ENGINEERING_STANDARDS.md`（六态证据、FDE 上下文、11 节 Runbook Schema、风险分类、人工审批、兼容性矩阵、验证框架、发布治理）。
2. 能力模块：`CAPABILITY_MATRIX.md`；新增应用治理（资产清单/依赖/健康度/发布风险/升级兼容报告/GO-NO-GO）、数据库变更安全检查、集成工程、`runbooks/upgrade-decision.md`。
3. 验证：统一验证框架 14 项；AI 路由/触发为 `NOT_APPLICABLE`，场景为 `NOT_TESTED`；替换原兼容性空断言。
4. 安全：端点可配置、默认校验 TLS、全包 SHA256 与逐文件读回、卸载路径护栏与 `--dry-run`。
5. 发布：根级 `SHA256SUMS` + `dist/SHA256SUMS`，CI 扩展并加入无 AI 运行时断言。

## 兼容性

| 技能版本 | 平台坐标 | 状态 | 证据 |
|---|---|---|---|
| 1.0.0 | commit `31e1f537`（2026-09-02） | DOCUMENTED（HTTP 可达；运行时未核实） | `audit/gdmp-platform-audit.md` |
| 1.1.0 | commit `31e1f537`（2026-09-02） | DOCUMENTED（同基线，仅工程能力变更） | `manifest.yaml#compatibility_matrix` |
| 任一 | 其它坐标 | PENDING，禁止高风险操作 | 未取得证据 |

## 验证结果摘要（详见 `tests/VALIDATION_REPORT.md`）

- 结构类：frontmatter、manifest schema、链接/引用、runbook 章节、高风险门禁标记 → PASS。
- 安装类：本地知识包 install / verify / uninstall / dry-run 全部 PASS（临时目录，未触碰生产）。
- 环境类：运行时功能、容量、DB 恢复 → NOT_TESTED（无后台/SSH/DB 凭据）；AI 执行 → NOT_APPLICABLE。
- 工具类：shellcheck 未安装 → BLOCKED；Windows runner 缺失 → NOT_TESTED。
- 约定：静态结构 PASS 不等于业务验证 PASS。

## 安全审计

| 项 | 状态 | 结论 |
|---|---|---|
| 无 AI 运行时断言 | PASS | `native_skill_runtime: false` 且 `ai_execution: not_enabled`，CI 硬性校验 |
| 凭据传递 | PASS | 端点由环境变量配置，不落盘、不回显 |
| TLS | PASS | 默认校验证书；显式 `GDMP_INSECURE_TLS=1` 例外 |
| 卸载安全 | PASS | 版本格式、绝对路径、registry 校验后才删除；支持 `--dry-run` |
| 敏感信息扫描 | BLOCKED | 无凭据字面量；历史 IP/WAR 路径/MAC 需人工复核 |
| 生产只读默认 | PASS | manifest `constraints.production_readonly_by_default: true` |

> 未新增内部 IP、Token、账号或生产拓扑到公开文档；既有历史证据保留并在工程审计中登记为待复核。

## 升级与回滚

- 升级：`npm install -g github:zhubao315/gdmp-master#skill-v1.1.0`，或 `bash deploy/install.sh`（先校验 SHA256，再写入 `GDMP_KNOWLEDGE_HOME`）。
- 验证：`bash deploy/verify-install.sh`（逐文件读回）、`python3 scripts/validate-skill/validate.py`、`sha256sum -c SHA256SUMS`。
- 回滚：`bash deploy/uninstall.sh --dry-run` 预演后执行卸载；或恢复 `skill-v1.0.0` 标签资产。
- 明确：知识包安装/卸载与 GDMP 平台升级/回滚无关；AI 执行从未启用。

## 已知限制（不得宣称已验证）

- 无 GDMP 后台/SSH/DB 授权，运行时逐项能力、容量基线与 DB 恢复命令保持 PENDING / NOT_TESTED。
- 文档站 9191 不是产品后台；HTTP 200 仅证明可达，不等于健康。
- 远端发布与 GitHub Release 创建需仓库 owner 执行（本工作未推送、未创建远端 release）。
