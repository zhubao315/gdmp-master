# 验证报告（gdmp-master 2.0.0）

- 运行时间：2026-12-07
- 命令：`python3 scripts/validate-skill/validate.py`
- 状态定义：`ENGINEERING_STANDARDS.md` §7。约定：结构检查 PASS 不等于业务验证 PASS。
- 汇总：**PASS=15 FAIL=0 BLOCKED=3 NOT_TESTED=2 NOT_APPLICABLE=1**（21 项）
- 硬性断言：`native_skill_runtime: false`、`ai_execution: not_enabled`

| # | 检查 | 状态 | 证据/说明 |
|---|---|---|---|
| 1 | YAML Frontmatter | PASS | name + description 齐全 |
| 2 | Manifest Schema | PASS | 六态、五处版本一致（2.0.0）、`native_skill_runtime:false` / `ai_execution:not_enabled`、v2 字段 |
| 3 | Markdown 链接与文件引用 | PASS | 329 条本地引用可解析；8 条运行时/外部路径 NOT_TESTED |
| 4 | Runbook 必填章节 | PASS | 17 个 runbook × 11 节 |
| 5 | Shell/Python 静态分析 | BLOCKED | py_compile / bash -n / node --check 通过；shellcheck 未安装 |
| 6 | 敏感信息扫描 | BLOCKED | 无凭据字面量；29 个文件含历史拓扑/地址，需人工复核 |
| 7 | 外部 URL 安全 | BLOCKED | 24 处明文 http 引用需复核 |
| 8 | 安装/升级/卸载 | PASS | 临时目录 install / verify / uninstall / dry-run；安装器 check/dry-run |
| 9 | SHA256 完整性 | PASS | dist 三项 + 根级 114 个 tracked 文件全部通过 |
| 10 | Windows/Linux 兼容 | NOT_TESTED | 静态路径安全通过；无 Windows runner |
| 11 | 生产高风险操作拦截 | PASS | 11 个含破坏性命令的文件均带审批/备份/dry-run 标记 |
| 12 | Agent 路由/技能触发 | NOT_APPLICABLE | GDMP 无 Skill Runtime；硬性断言通过 |
| 13 | 真实场景验收 | NOT_TESTED | 10 场景需授权测试环境/模拟数据；未伪造 |
| 14 | 结构与业务验证区分 | PASS | 报告约定生效 |
| 15 | v2 目录结构 | PASS | 9 个目录齐全 |
| 16 | SKILL.md 路由精简 | PASS | 61 行、8 张模块卡、无地址字面量 |
| 17 | 治理模板 + Schema | PASS | 4 模板 + change record；7 类 schema；结构级 |
| 18 | 十大模拟场景 | PASS | SC-01..SC-10 五段式；全部 NOT_TESTED |
| 19 | 备份成功 vs 恢复成功 | PASS | dual status、RPO/RTO、恢复验证 |
| 20 | 变更管理八字段 | PASS | 原因/影响/风险/审批/备份/预演/执行/回滚 |
| 21 | 兼容性矩阵 + checker | PASS | 十域模板 + 报告 + GO/NO-GO checker；检查器逻辑已测 |

## 不可自动验证项（明确不写 PASS）

- 运行时能力、容量基线、DB 恢复命令、历史应用验证 → PENDING / NOT_TESTED。
- 十个场景未在测试环境执行 → NOT_TESTED。
- AI 加载/执行 → NOT_APPLICABLE（无 Skill Runtime），不得写 PASS。
- shellcheck、Windows 执行、历史拓扑脱敏复核 → BLOCKED / NOT_TESTED。

> 合成数据仅用于验证 `scripts/compat/check.py`、`scripts/backup/verify.py` 的逻辑，不作为生产验证结果。
