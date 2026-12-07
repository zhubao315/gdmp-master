# Skill Card — Integration Engineering

- **触发**：REST 接口异常、ActiveMQ 消息可靠性、重试幂等、超时、鉴权、第三方数据交换。
- **事实源**：`references/integration-engineering.md`、`references/services-and-dependencies.md`、`runbooks/integration-recovery.md`。
- **输出**：集成依赖清单 + 异常诊断与恢复记录。
- **证据要求**：接口形态来自文档（DOCUMENTED）；ActiveMQ/cas-client 来自 WAR（CODE_DERIVED）；现场清单 PENDING。
- **门禁**：共享依赖变更评估全部依赖应用；禁止绕过平台权限自建远程执行通道。
- **禁止**：不得虚构 MCP/AI 集成；不得在公开文档记录第三方账号/Token。
