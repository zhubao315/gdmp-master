# Skill Card — Application Lifecycle Management

- **触发**：应用盘点、发布前评估、版本管理、健康度与风险分级。
- **事实源**：`references/application-governance.md`、`references/application-lifecycle.md`、`references/application-release-standard.md`、`examples/application-inventory.md`。
- **输出**：应用资产清单（负责人/版本/依赖/发布历史/健康度/风险等级）+ 发布规范执行记录。
- **证据要求**：后台只读导出 + 现场台账；无凭据的运行时项保持 PENDING。
- **门禁**：发布 MEDIUM~HIGH，须审批 + 备份 + 测试环境验证；DB 与应用回滚分离。
- **禁止**：未采集字段不填"正常"；应用回滚不等于 DB 回滚。
