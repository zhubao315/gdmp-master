# Skill Card — Upgrade Compatibility Engineering

- **触发**：升级前检查、兼容性报告、GO/NO-GO 决策、历史应用验证。
- **事实源**：`references/upgrade-guide.md`、`references/migration-guide.md`、`references/application-governance.md`、`examples/compatibility-matrix.md`、`runbooks/upgrade-decision.md`。
- **输出**：10 域 Compatibility Report + GO / NO-GO / BLOCKED + 证据。
- **证据要求**：平台/JDK/Spring/DB/应用/组件/流程/数据模型/权限/第三方十项；无历史应用验证不得宣布兼容。
- **门禁**：HIGH（R6/R7）；无未关闭 HIGH 项、备份可校验、审批齐全才可 GO。
- **禁止**：不得借知识包/升级引入 AI/MCP 通道；不得把应用回滚当数据库回滚。
