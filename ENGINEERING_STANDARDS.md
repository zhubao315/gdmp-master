# 工程标准（gdmp-master）

> 版本：1.0 · 生效版本：`skill v1.1.0` · 适用边界：本包是 GDMP 的**版本化运维知识包**，GDMP 无原生 AI Agent/Skill Runtime（`audit/gdmp-skill-runtime-audit.md`），`native_skill_runtime: false`、`ai_execution: not_enabled` 必须永久保持。
> 本文件是证据口径、流程门禁与验证状态的唯一标准；`SKILL.md` 与 `manifest.yaml` 中的相关字段必须与之保持一致。

## 1. Evidence Ledger（证据账本）

### 1.1 统一状态（六态，必须原样使用）

| 状态 | 含义 | 允许的操作 | 原中文口径映射 |
|---|---|---|---|
| `VERIFIED` | 在授权环境实测/实读，有可复核证据 | 可作为操作依据 | 已验证 |
| `CODE_DERIVED` | 由 WAR/配置/随包文档推导 | 可作判断依据，不得声称源码级审计 | 文档推导 / 配置实测推导 |
| `DOCUMENTED` | 仅来自产品/厂商文档，本地未验证 | 只能作为背景，不能直接执行 | （原散落在"已验证"中的文档口径） |
| `ASSUMED` | 显式假设，尚未验证 | 仅用于规划，执行前必须升级为 VERIFIED | （新增） |
| `PENDING` | 缺后台/SSH/DB 凭据或证据 | **禁止作为操作依据**，必须报告受阻 | 待确认 / 受阻 |
| `NOT_APPLICABLE` | 当前环境不存在该对象 | 不生成命令，不虚构配置 | 不适用；亦用于 AI 执行/RAG 等不存在能力 |

`NOT_APPLICABLE` 的典型对象：AI Skill 加载与调用、向量库、未部署的组件/流程。不得把 `NOT_APPLICABLE` 写成 PASS。

### 1.2 账本条目格式

```
id: EV-YYYYMMDD-NN
claim: <一句话结论>
status: VERIFIED|CODE_DERIVED|DOCUMENTED|ASSUMED|PENDING|NOT_APPLICABLE
evidence: [<仓库内路径:行号 或 授权环境的采集命令与输出摘要>]
captured_at: <ISO-8601>
review_by: <ISO-8601 或 触发条件>
owner: <角色，不写个人凭据>
confidence: high|medium|low
```

机器可读登记位于 `manifest.yaml#evidence_ledger`。`PENDING` 条目不得作为 runbook 操作前提，除非 runbook 显式标注"待确认，先验证"。

## 2. FDE Context（项目上下文）

FDE = **Facts / Decisions / Evidence**。

- **Facts**：文档站与产品入口（公开端点可写，内网用占位符）、观测 commit、技术栈、部署形态、已知介质。
- **Decisions**：知识包安装形态（不注册 AI 运行时）、只读默认、审批门槛、DB 与应用回滚分离、不触碰 AI-Agent 平台边界。
- **Evidence**：WAR 无 Skill 组件（VERIFIED）、远端仅文档站（VERIFIED）、无后台/SSH 凭据（PENDING）、运行时能力未核实（PENDING）。

机器可读上下文位于 `manifest.yaml#fde_context`。上下文变更必须先更新 FDE，再更新其他文档。

## 3. Runbook Schema（操作流程规范）

### 3.1 必备章节（11 节，顺序固定；标题允许同义别名）

| # | 章节 | 别名 |
|---|---|---|
| 1 | 适用版本 | 适用范围 |
| 2 | 适用环境 | 操作环境 |
| 3 | 风险分级 | 风险等级 |
| 4 | 前置条件 | — |
| 5 | 诊断步骤（只读先行） | 需要检查的信息 |
| 6 | 操作命令 | 具体操作 |
| 7 | 预期结果 | — |
| 8 | 成功判据 | 验收标准 |
| 9 | 故障处理 | 失败处理 |
| 10 | 回滚 | 回滚步骤 |
| 11 | 记录和验证 | 操作记录 |

### 3.2 强制内容

- 头部必须声明证据来源、知识包性质（非 AI 可执行）、生产只读默认、变更审批要求。
- 删除容器/卷、DROP/DELETE、覆盖配置、发布 WAR、清队列、改表等不可逆操作必须出现"审批 + 备份 + dry-run"门禁标记。
- 未知值用 `<占位符>` 并写明取值来源（现场台账/交付文档）；不得编造具体 IP/账号/密码/MAC。
- 末尾记录表包含执行人、审批人、证据状态、回滚点。

新增 runbook 必须通过 `scripts/validate-skill/validate.py` 的章节检查后才可发布。

## 4. Risk Classification（风险分类）

| 等级 | 判据 | 示例 | 门禁 |
|---|---|---|---|
| `HIGH` | 不可逆、影响生产可用/数据、升级兼容未知 | 平台升级、WAR 发布、删卷、DROP/DELETE、清 MQ 队列、admin 账号重建、DB 迁移 | 书面审批 + 窗口 + 备份 + 测试环境演练 + 回退点；默认禁止 |
| `MEDIUM` | 可回退的配置/局部变更 | 改 `application-default.properties`、数据源/组件配置、重启容器、定义导出导入 | 审批 + 备份 + dry-run + 验收 |
| `LOW` | 纯只读采集与诊断 | HTTP 探测、日志/`jstack`/`jstat`、配置快照 | 无需变更审批；不得输出凭据 |

风险条目登记于 `audit/gdmp-risk-register.md`；`manifest.yaml#risk_classification` 提供结构化等级。证据不足时风险等级只能上调。

## 5. Human Approval（人工审批）

默认策略：**生产环境只读**；知识包安装不等于获得任何生产权限。

| 操作 | 等级 | 审批人（角色） | 必备前置 |
|---|---|---|---|
| 平台升级 / DB 迁移 / 回滚 | HIGH | 变更审批人 + 平台 owner + DBA | 应用+DB 双备份、测试环境兼容性验证、回退点、窗口 |
| 应用发布 / 组件安装 / 流程部署 | MEDIUM | 应用 owner + 平台 owner | 测试验证、备份、审批 |
| 配置变更 / 容器重启 / 索引调整 | MEDIUM | 值班负责人 | 备份、dry-run、冒烟方案 |
| 只读巡检 / 探测 / 诊断 | LOW | 无 | 不输出凭据 |

审批记录写入 runbook 的"记录和验证"表；无审批记录一律报告"未完成/受阻"。知识包中的脚本均为只读或占位，不得自行执行生产变更。

## 6. Compatibility Matrix（版本兼容性）

`manifest.yaml#compatibility_matrix` 为唯一机器可读矩阵，字段：`skill_version`、`platform_coordinate`、`status`（六态之一）、`evidence`、`notes`。

规则：

1. 未列入矩阵的组合一律 `PENDING`，禁止高风险操作。
2. 知识包版本与平台版本独立；GDMP 无具体版本号，以 commit-hash + 台账作为坐标。
3. 当前基线：skill 1.0.0/1.1.0 × commit `31e1f537`（DOCUMENTED/VERIFIED 混合，证据 `audit/gdmp-platform-audit.md`）；无后台凭据的运行时项 PENDING。
4. 知识包升级覆盖 `.installed/<version>` 前须记录旧版本与 registry；历史 tag `skill-v1.0.0` 不得改写。

## 7. Validation Framework（自动化验证）

统一入口：`python3 scripts/validate-skill/validate.py`（全量）；`--quick` 仅做原有结构校验。输出逐项状态：`PASS` / `FAIL` / `BLOCKED` / `NOT_TESTED` / `NOT_APPLICABLE`。

| # | 检查 | 类型 | 本包状态说明 |
|---|---|---|---|
| 1 | YAML Frontmatter | 静态 | PASS |
| 2 | Manifest Schema（含 `native_skill_runtime:false`、`ai_execution:not_enabled`） | 静态 | 硬性断言 |
| 3 | Markdown 链接与本地引用完整性 | 静态 | 外部现场路径标记 NOT_TESTED |
| 4 | Runbook 必填章节（11 节） | 静态 | — |
| 5 | Shell/Python 静态分析（shellcheck 缺失 → BLOCKED） | 静态 | — |
| 6 | 敏感信息扫描 | 静态 | 历史拓扑只告警，不自动删除 |
| 7 | 外部 URL 安全检查 | 静态 | 内网地址告警 |
| 8 | 安装/升级/卸载测试 | 环境相关 | 本地知识包可测 |
| 9 | SHA256 完整性（全包清单） | 静态 + 环境相关 | — |
| 10 | Windows/Linux 路径兼容 | 静态 | — |
| 11 | 生产高风险操作拦截（审批门禁标记） | 静态 | — |
| 12 | Agent 路由/技能触发 | 环境相关 | `NOT_APPLICABLE`（无 Runtime） |
| 13 | 真实场景验收 | 人工/授权环境 | NOT_TESTED（需后台/DB 授权） |
| 14 | 结构检查与业务验证区分 | 报告约定 | 结构 PASS ≠ 业务 PASS |

## 8. Release Governance（发布治理）

- 版本：Semantic Versioning；`VERSION`、`manifest.yaml`、`package.json`、`dist/VERSION`、`dist/manifest.yaml` 五处一致。
- 变更记录：`CHANGELOG.md` 倒序；发布说明 `RELEASE_NOTES.md` 列出变更、兼容性、限制、安全审计、升级与回滚。
- 完整性：`dist/SHA256SUMS` 覆盖全部发布文件；发布前校验并留存。
- 历史资产：tag `skill-v1.0.0` 保留 v1.0.0，不覆盖、不改写。
- CI：workflow 执行验证框架，失败不得合并；`native_skill_runtime:false` / `ai_execution:not_enabled` 为硬性门禁。
- 发布前安全审计：敏感信息扫描、高风险操作门禁检查、无 AI 执行声明检查，结果写入 Release Notes。
- 回滚：升级失败恢复上一版本介质并复验 SHA256，按 `runbooks/install.md` / `install-verification.md` 的登记流程卸载知识包；明确声明 AI 执行从未启用。
