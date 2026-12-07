# Skill Card — Workflow Engineering

- **触发**：流程执行异常、节点失败、超时/重试/补偿、在途实例兼容、队列积压。
- **事实源**：`references/workflow-management.md`、`runbooks/workflow-diagnosis.md`、`runbooks/workflow-engineering.md`。
- **输出**：流程定义/版本/实例/节点/任务诊断记录 + 恢复方案。
- **证据要求**：Quartz/Hazelcast/ActiveMQ 配置实测；流程实例运行时 PENDING（无后台凭据）。
- **门禁**：清队列/改流程数据 HIGH（丢消息风险，审批+备份）；只读诊断 LOW。
- **禁止**：不得默认回滚应用即可回滚流程数据；不得把「智能推荐」写成 Skill Runtime。
