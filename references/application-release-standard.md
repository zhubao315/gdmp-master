# 应用发布规范（Application Release Standard）

> **证据状态**：`CODE_DERIVED`（发布流程、环境隔离、备份与回滚要求来自 `references/application-lifecycle.md`、`references/migration-guide.md`、运营文档）｜`ASSUMED`（版本号规范与发布清单为本知识包建议）｜`PENDING`（现场发布台账、审批单号、环境台账）。
> 生产默认只读；应用发布为 MEDIUM~HIGH 变更，须审批 + 测试验证 + 备份 + 窗口 + 回滚方案。

## 1 发布对象

- 应用配置 pkg（UI/变量/角色/权限/脚本等）；业务数据走迁移流程，不与应用配置发布混淆。
- 前端静态资源与 `webapps/ROOT` 内容；组件包（见 `references/component-lifecycle.md`）。
- 数据库脚本/数据模型变更**独立**为 DB 方案（R7），不与应用发布合并为一条"已回滚"。

## 2 版本号与介质

- 应用版本号 `<major>.<minor>.<patch>`；每次发布记录版本号、变更说明、审批单、介质 SHA256、回滚预案。
- 介质校验：`sha256sum <pkg_or_war>`；保留当前版本备份与目标介质。

## 3 环境隔离与晋升

- 环境：DEV / TEST / QAS / UAT / PRD（文档口径）；配置按环境隔离；发布包按环境迁移。
- 晋升顺序：测试环境验证 → 审批 → 低峰窗口 → 生产 → 验收 → 复盘。

## 4 发布流程

1. **变更原因 / 影响范围**：应用/组件/流程/数据源/第三方；风险等级 HIGH/MEDIUM/LOW（`ENGINEERING_STANDARDS.md` §4）。
2. **审批**：变更单 `<CHG-...>`；审批人角色；窗口 `<CHANGE_WINDOW>`。
3. **备份状态**：应用 + 配置 + DB 三项备份可校验（SHA256/路径/时间）。
4. **预演结果**：测试环境验证 PASS/FAIL/BLOCKED/NOT_TESTED；dry-run。
5. **执行结果**：发布输出、启动日志无 `Caused by`/`relation already exists`、错误码正常。
6. **验收**：健康检查 + 关键业务冒烟 + 历史应用/组件/流程回归 + 发布后观察。
7. **回滚结果**：应用与 DB 分别记录；或明确 NOT_APPLICABLE（未回滚）。

变更记录使用 `examples/change-record.md`；发布执行用 `runbooks/application-publish.md`。

## 5 数据库安全

- DDL/DML 须 `examples/migration-safety-checklist.md`；`references/database-change-safety.md` 全部 PENDING 关闭后方可 GO。
- 不得未经备份执行不可逆迁移；不得把应用回滚当 DB 回滚。

## 6 禁止

- 未经验证的 GDMP 功能不得描述为真实功能。
- 未采集项写 PENDING；不写"正常"；不伪造发布证据。
- 知识包自身发布与 GDMP 应用发布分开；知识包安装不授予任何生产权限。
