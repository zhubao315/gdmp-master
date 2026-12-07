# Skill Card — Designer & Component Engineering

- **触发**：设计器配置变更、组件注册/版本/依赖/兼容、组件发布回滚。
- **事实源**：`references/component-lifecycle.md`、`references/designer-operations.md`、`examples/component-registry.md`。
- **输出**：组件登记 + 组件兼容性矩阵；组件发布/回滚记录。
- **证据要求**：组件中心导出、介质 SHA256、平台版本坐标；数量/版本为文档口径 → DOCUMENTED，运行时 PENDING。
- **门禁**：组件安装/覆盖 MEDIUM；主键冲突清理 SQL 为 HIGH（审批+备份+WHERE 核对）。
- **禁止**：自定义组件 ≠ AI Skill；不得宣称 AI 加载/执行组件。
