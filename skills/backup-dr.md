# Skill Card — Backup & Disaster Recovery

- **触发**：备份与恢复、RPO/RTO、恢复演练与验证、灾备评估。
- **事实源**：`references/backup-restore.md`、`references/database-change-safety.md`、`runbooks/backup-restore-drill.md`、`examples/backup-dr-plan.md`。
- **输出**：备份清单（DB/配置/应用资产/工作流/文件）+ 恢复步骤 + RPO/RTO + 演练记录。
- **证据要求**：脚本/路径/配置实测；现场备份任务与恢复验证 PENDING（无凭据）。
- **门禁**：恢复 HIGH（审批+dry-run+保留现场快照）；无业务写入实例演练。
- **禁止**：**备份成功 ≠ 恢复成功**；禁止无备份的不可逆操作；DB 与应用恢复分开；知识包安装不是 GDMP 灾备。
