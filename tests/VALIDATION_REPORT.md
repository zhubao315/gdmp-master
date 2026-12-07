# 验证报告（gdmp-master）

> 由 `python3 scripts/validate-skill/validate.py` 生成结果摘要。状态定义见 `ENGINEERING_STANDARDS.md` §7。
> 硬性断言：`native_skill_runtime: false`、`ai_execution: not_enabled`。AI 执行/路由测试为 `NOT_APPLICABLE`，不得写 PASS。

## 本次结果（开发中快照，发布前更新）

| # | 检查 | 状态 | 说明 |
|---|---|---|---|
| 1 | YAML Frontmatter | PASS | name + description 齐全 |
| 2 | Manifest Schema | FAIL（待 Stage 6 同步 dist） | 六态、无 Skill Runtime 断言、五处版本一致；dist 副本待同步 |
| 3 | Markdown 链接与引用 | FAIL（待报告文件补齐） | 本地引用可解析；运行时脚本路径按外部证据 NOT_TESTED |
| 4 | Runbook 必填章节 | PASS | 12 × 11 节 |
| 5 | 脚本静态分析 | BLOCKED | shellcheck 未安装；其余静态检查 PASS |
| 6 | 敏感信息扫描 | BLOCKED | 未发现凭据字面量；历史拓扑需人工复核 |
| 7 | 外部 URL 安全 | BLOCKED | 明文 http 引用需复核 |
| 8 | 安装/升级/卸载 | PASS | 本地知识包 install/verify/uninstall/dry-run 全部通过（临时目录） |
| 9 | SHA256 完整性 | PASS | dist 三项校验通过（发布时扩至全包） |
| 10 | Windows/Linux 兼容 | NOT_TESTED | 静态路径安全 PASS；无 Windows runner |
| 11 | 高风险操作拦截 | FAIL（待门禁标记补齐） | deploy/uninstall.sh 与 bin/install.js 待补审批/备份/dry-run 标记 |
| 12 | Agent 路由/触发 | NOT_APPLICABLE | GDMP 无 Skill Runtime |
| 13 | 真实场景验收 | NOT_TESTED | 需后台/DB 授权 |
| 14 | 结构与业务验证区分 | PASS | 报告约定生效 |

## 不可自动验证项

- 运行时能力、容量基线、DB 恢复命令 → PENDING / NOT_TESTED（无后台/SSH/DB 凭据）。
- AI 加载/调用与路由 → NOT_APPLICABLE（无 Skill Runtime）。

最终发布结果见 `RELEASE_NOTES.md`。
