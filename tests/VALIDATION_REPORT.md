# 验证报告（gdmp-master 1.1.0）

- 运行时间：2026-12-07
- 命令：`python3 scripts/validate-skill/validate.py`、`python3 tests/compatibility/test_compatibility.py`
- 状态定义：`ENGINEERING_STANDARDS.md` §7。约定：结构检查 PASS 不等于业务验证 PASS。
- 汇总：**PASS=8 FAIL=0 BLOCKED=3 NOT_TESTED=2 NOT_APPLICABLE=1**

| # | 检查 | 状态 | 证据/说明 |
|---|---|---|---|
| 1 | YAML Frontmatter | PASS | name + description 齐全 |
| 2 | Manifest Schema | PASS | 六态、五处版本一致（1.1.0）、无 Skill Runtime 硬断言、dist 同步 |
| 3 | Markdown 链接与文件引用 | PASS | 171 条本地引用可解析；7 条运行时脚本路径按外部证据 NOT_TESTED |
| 4 | Runbook 必填章节 | PASS | 12 个 runbook × 11 节 |
| 5 | Shell/Python 静态分析 | BLOCKED | py_compile / bash -n / node --check 通过；shellcheck 未安装 |
| 6 | 敏感信息扫描 | BLOCKED | 无凭据字面量；28 个文件含历史 IP/WAR 路径/MAC，需人工复核 |
| 7 | 外部 URL 安全 | BLOCKED | 23 处明文 http 引用需复核（多为历史证据） |
| 8 | 安装/升级/卸载 | PASS | 临时目录中 install / verify / uninstall / dry-run 全部通过 |
| 9 | SHA256 完整性 | PASS | dist 三项 + 根级 76 个 tracked 文件全部校验通过 |
| 10 | Windows/Linux 兼容 | NOT_TESTED | 静态路径安全通过；无 Windows runner |
| 11 | 生产高风险操作拦截 | PASS | 8 个含破坏性命令的文件均带审批/备份/dry-run 标记 |
| 12 | Agent 路由/技能触发 | NOT_APPLICABLE | GDMP 无 Skill Runtime；硬性断言通过 |
| 13 | 真实场景验收 | NOT_TESTED | 需后台/DB 授权，未用模拟结果替代 |
| 14 | 结构与业务验证区分 | PASS | 报告约定生效 |

## 兼容性测试

- 静态矩阵 + 无 AI 运行时硬断言 PASS；运行时兼容性 `NOT_TESTED`（无后台/宿主机/DB 凭据）。
- 结论：知识包 1.1.0 与 commit `31e1f537` 的组合按文档与 WAR 证据标 DOCUMENTED；未把可达性写成健康。

## 不可自动验证项（明确不写 PASS）

- 运行时能力、容量基线、DB 恢复命令 → PENDING / NOT_TESTED。
- AI 加载与调用 → NOT_APPLICABLE（无 Skill Runtime），不得写 PASS。
- Windows 执行、shellcheck、历史拓扑脱敏复核 → BLOCKED / NOT_TESTED。
