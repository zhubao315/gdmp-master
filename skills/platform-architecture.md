# Skill Card — Platform Architecture

- **触发**：接手 GDMP 平台、升级前建立基线、依赖/安全边界梳理。
- **事实源**：`audit/gdmp-architecture-report-v2.md`、`references/platform-architecture.md`、`references/services-and-dependencies.md`、`scripts/platform_baseline/collect.py`。
- **输出**：架构基线（栈/版本/拓扑/端口/安全边界）+ 版本差异报告；未验证项 PENDING。
- **证据要求**：WAR jar 实测、配置必填项、HTTP 探测、部署记录；文档站 9191 不是产品后台。
- **门禁**：只读采集；不假设可访问宿主机/DB；无源码不做源码级 Diff。
- **禁止**：把文档功能描述写成运行时事实；不得新增 AI Skill Runtime 能力声明。
