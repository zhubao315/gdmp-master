# Schemas（治理产物契约）

`artifacts.schema.json`（JSON Schema draft 2020-12）定义 v2.0 的九类产物：

| `$defs` | 用途 | 消费方 |
|---|---|---|
| `architectureBaseline` | 平台架构基线与版本差异 | `audit/gdmp-architecture-report-v2.md`、`scripts/platform_baseline/collect.py` |
| `applicationInventoryEntry` | 应用资产清单 | `examples/application-inventory.md`、`scripts/templates/check.py` |
| `componentRegistryEntry` | 组件资产登记与兼容性 | `examples/component-registry.md` |
| `compatibilityReport` | 升级兼容性报告 + GO/NO-GO | `scripts/compat/check.py`、`examples/compatibility-report.md` |
| `migrationSafetyChecklist` | 迁移安全检查 | `examples/migration-safety-checklist.md` |
| `changeRecord` | 变更管理机制八字段 | `examples/change-record.md` |
| `scenarioResult` | 10 个模拟场景五段式 | `runbooks/simulation-scenarios.md` |
| `backupVerification` | 备份/恢复分离验证 | `examples/backup-dr-plan.md`、`runbooks/backup-restore-drill.md` |
| `evidenceStatus` / `resultStatus` | 六态证据与五态结果 | 全局 |

## 校验

```bash
python3 scripts/templates/check.py         # 四个关键模板字段完整性
python3 scripts/schemas/validate_artifacts.py   # JSON 产物契约（jsonschema 缺失 → BLOCKED）
```

## 硬性约束

- 不得出现 AI 执行/Skill Runtime 相关必填字段：`native_skill_runtime: false`、`ai_execution: not_enabled`。
- 所有 owner/approver 字段写"角色"，不写账号或凭据。
- 地址、账号、密码、生产拓扑一律占位；`PENDING` 项不得写成 PASS。
