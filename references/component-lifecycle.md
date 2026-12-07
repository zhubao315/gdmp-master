# 组件生命周期管理（Component Lifecycle）

> **证据状态**：`DOCUMENTED`（组件体系范畴、自定义组件扩展机制）｜`CODE_DERIVED`（主键冲突处置、`GdmpTableMigrate` 边界来自运维文档）｜`PENDING`（现场组件台账、版本、依赖、兼容性、发布回滚记录）｜`NOT_APPLICABLE`（自定义组件 = AI Skill；组件 = AI 执行）。
> 生产默认只读；组件安装/覆盖/发布/回滚须审批 + 测试验证 + 备份。

## 1 组件资产登记（Component Registry 模板：`examples/component-registry.md`）

每个组件登记：组件 ID、名称、类型（builtin/custom/plugin）、版本、来源、校验值 SHA256、依赖组件、兼容平台版本坐标、安装状态、发布/回滚介质与操作号、证据状态。
- 产品文档口径"500+ 功能组件"与"15 类组件中心"为 DOCUMENTED，非运行时枚举。
- 组件元数据在 DB，组件包在应用；两侧回滚分别制定（R7）。

## 2 设计器集成

- 页面画布、APP、报表、大屏四类设计器使用组件；组件必填/联动/长度/格式校验属配置变更，等同上线变更。
- 升级后组件显示异常的已知现象：表格不显示复选框（Mongo 脚本内容 PENDING）；样式 `value too long 128` 需扩 `t_sys_config.app_to_logon_pic` 至 `varchar(4000)`（审批+备份）；手工改库可能与 `GdmpTableMigrate` 冲突。

## 3 版本管理

- 组件遵循平台应用版本记录/回滚；升级前盘点已安装组件及版本/依赖，导出清单，在测试环境验证。
- 组件上传主键冲突：`delete FROM gdmp.t_gdmp_file_item where file_uri like '%component_package_path%';` → 先 `SELECT count(*)` 核对 WHERE 命中、备份后执行，需审批（见 `references/component-management.md` §3）。

## 4 兼容性矩阵

- `examples/compatibility-matrix.md` 中"组件兼容性"一行；细化到每个自定义组件一行：组件版本 × 平台坐标 × 状态 × 证据。
- 未在目标平台版本的测试环境验证的组件一律 PENDING，不得写 VERIFIED。
- 组件运行时依赖第三方（OCR/AI/IoT/爬虫/支付/地图等功能插件）须列入 `references/integration-engineering.md` 依赖盘点；接入外部系统不等于 Skill Runtime。

## 5 发布与回滚

1. 测试环境安装与功能验证（组件可用、显示、依赖、权限）。
2. 备份组件包 + 组件元数据 + 相关 `t_gdmp_file_item`/`t_icon` 等表。
3. 审批后低峰发布；冒烟（组件加载、应用使用、设计器渲染）。
4. 失败回退组件包 + 元数据（分别制定，不默认互逆）。

## 6 纪律

- 不得把 `SKILL.md`/知识包文件当作组件安装；不得宣称 AI 加载/执行组件。
- 不输出组件内嵌凭据；组件扩展机制需经审批纳入平台权限体系后再评估集成。
