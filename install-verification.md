# gdmp-master 知识包安装与验证报告（2026-11-24）

## 环境
- 文档站 9191；产品实例 192.168.1.32:8080 / 219.142.87.231:3280（HTTP 200 实测，commit 31e1f537…）。
- GDMP 宿主机无 SSH/RDP 凭据 → 运行时细节标「待确认」，未尝试未授权访问。

## 决定性限制
GDMP **无 AI Agent/Skill 运行时**：WAR 无 ai-agent/mcp/skill/llm/vector/embedding 组件；文档「AI 能力」为业务功能；无 Skill 管理页面证据。
→ 本包是「版本化运维知识包」，`manifest.yaml` 明确 `native_skill_runtime: false`、`ai_execution: not_enabled`。
→ **不宣称 AI 已加载或已执行**。「文件已安装」≠「AI 执行能力已启用」。

## 已验证（PASS）
| 项 | 证据 |
|---|---|
| 审计 | 8 份报告落盘 `audit/` |
| 结构 | validate-skill OK；structure PASS；18 references + 11 runbooks + 4 测试类齐全 |
| 校验 | `dist/SHA256SUMS` 对 SKILL.md/manifest/VERSION 三项 OK |
| 安装 | `deploy/install.sh` 将知识包写入 `.installed/1.0.0`，登记 registry |
| 读回 | `deploy/verify-install.sh` 比对安装内容与源 SKILL.md 一致；registry 显示 `ai_execution: not_enabled` |
| 端点 | 9191 / 1.32:8080 / 231:3280 均 HTTP 200（仅证明可达，不等于健康） |

## 未验证 / 受阻
- GDMP 运行时功能逐项核实（无后台凭据）。
- 宿主机资源与容量基线（无 SSH/RDP；本机资源不能替代）。
- 所有场景测试需授权环境执行，当前标「待执行」，未批量伪造通过证据。

## Skillshub 安装与 8060 调用实测（2026-12-17，v2.0.0 内容）

Skillshub（https://192.168.1.3:8060）`me` 私有库 + `me/assistant` 工作空间，内容 = 仓库 v2.0.0（`59a5f00`）SKILL.md。

| 项 | 结果 | 证据 |
|---|---|---|
| 官方上传 | PASS | `POST /api/skillshub/private/upload` 200；canonical hash `sha256:62dbd41a…7830` 一致 |
| 读回校验 | PASS | `GET /private/gdmp-master` content 字节一致；`/download` zip 内 SKILL.md 字节一致 |
| workspace 安装 | PASS | `profile/skills/gdmp-master/SKILL.md` 字节一致；`/api/v2/workspaces/assistant/skills` 列出 `ai-agent-master`+`gdmp-master` |
| G1 技能路由 | PASS | invoke `b3a1882d-3f82…` completed；正确路由到 Platform Architecture 模块卡 + references，遵守「一次最多 2–3 份参考」规则 |
| G2 资源评估 | PASS | invoke `3a46e107-f816…` completed；显式假设 + 证据分级 + 置信度；**如实报告沙箱内仅 SKILL.md 单文件（references/runbooks 缺失）标 BLOCKED**，符合「不编造」原则 |
| G3 升级兼容性（只读） | PASS | invoke `52d367ec-2f62…` completed；只读声明 + 检查维度 + GO/NO-GO 规则齐全 |

注：Skillshub 分发单文件 SKILL.md，studio 沙箱读不到 `skills/`、`references/` 等包内文件（边界策略）；agent 按技能规范如实降级标注，与 ai-agent-master 2.2.1 验证结论一致。脚本级执行需宿主机完整包。

## 本地 GDMP 部署实测（192.168.1.3，2026-12-17）

按 `private-cloud-deploy` 技能 + `.57` 实测模板在本机部署单套 GDMP 并验证可用：
容器 `3280-5432-gdmp-app`（8080）/`3280-5432-gdmp-db`（5432）；`/` 与 `currentSysTime` 200；
无头浏览器 E2E 登录 PASS（admin，RSA 加密提交）；管理控制台 `config.html#/home` 全菜单可用；
`docker restart` 后 ~30s 恢复、数据完好。详见 `/data/gdmp/DEPLOY-192.168.1.3.md`。
知识包中「GDMP 无原生 Skill 运行时」结论不受影响：本次是**平台侧**部署验证，非 GDMP 内 AI 能力。

## 结论
`gdmp-master` 作为版本化运维知识包已真实安装并通过结构与读回验证；AI 执行能力按事实标注为未启用。
2026-12-17 补充：Skillshub 私有库/workspace 安装与 8060 平台侧调用（路由/评估/只读清单）全部 PASS；
本机 GDMP 实例部署至可用（登录 + 管理控制台验证）。取得授权后补充运行时审计与场景测试。
