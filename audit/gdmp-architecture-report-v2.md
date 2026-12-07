# GDMP 完整架构报告（v2.0）

> 状态：基于 `audit/gdmp-architecture.md`、`gdmp-data-architecture.md`、`gdmp-platform-audit.md`、`gdmp-services.md`、`references/*`（2026-11-24 实测 + 文档证据）整理。新采集需产品后台/宿主机/DB 授权。
> 不将未经验证功能写成真实能力；全部未取证项 `PENDING`；不写入任何内部凭据或生产敏感值。

## 1 平台整体架构

```
业务用户 / 管理员
      │ HTTP(S)
      ▼
[边缘 / 反向代理 / SLB（部署记录）] ──> [GDMP Tomcat 9 + JDK8 (Spring Boot 1.5.22, React SPA 壳)]
                                          │
        ┌─────────────────────────────────┼─────────────────────────────────┐
        ▼                                 ▼                                 ▼
  [应用引擎：页面/APP/报表/大屏]     [工作流引擎 Quartz + ActiveMQ]      [数据引擎 Druid + 多库驱动]
  [设计器：模型/表单/页面/组件]      [Hazelcast 集群（默认关闭）]         [PostgreSQL 16.16（应用+业务数据）]
        └─────────────────────────────────┴─────────────────────────────────┘
                                          │
                     [组件体系 / 内容中心 / 统一权限 / 运行维护]
                                          │
                     [第三方：REST/WebService/MQ/JDBC/文件/SSO/OA/ERP]（PENDING）
```
> 分层为文档与部署记录推导；运行时逐项确认 PENDING。无 AI Agent / MCP / Skill 子系统（WAR 实测无相关组件）。

## 2 核心模块与服务依赖

- 模块清单见 `audit/gdmp-module-inventory.md` + `references/module-inventory.md`（文档描述，PENDING 运行时核实）。
- 运行时支撑 jar（WAR 实测 328 个 jar，70 个 gdmp-* 自有模块）：Spring Boot/Security 1.5.22/4.2、nutz 1.r.69、Druid 1.2.28、Hazelcast 3.12.13、Quartz 2.3.2、Groovy 2.5.23、ActiveMQ 5.16.8、fastjson2 2.0.66、hutool 5.8.48、cas-client 3.5.0、aspose-words/cells、oshi（版本号为随包文档口径）。
- 依赖边：应用→数据源/组件/流程/接口/MQ/第三方/文件（见 `references/application-governance.md`）；流程→MQ→处理节点；应用元数据/流程状态/业务数据→DB。

## 3 Spring Boot / Tomcat / JDK 兼容

| 项 | 当前证据 | 兼容性检查 | 状态 |
|---|---|---|---|
| JDK | Tomcat 9 + JDK8 Corretto 容器 | 目标 JDK 与容器镜像 `tomcat:9.0.120-jdk8-corretto` 兼容性 | PENDING |
| Spring Boot | 1.5.22.RELEASE（WAR 实测） | 目标升级路径与第三方库兼容（fastjson2/hutool 已知变化） | PENDING |
| Tomcat | Tomcat 9 | 目标版本兼容；`setenv.sh`、`server.xml` 差异 | PENDING |
| Spring Security | 4.2.13.RELEASE | `transport-encryption.properties`、`security.properties` 兼容 | PENDING |
| Groovy | 2.5.23 业务脚本 | 目标版本脚本兼容 | PENDING |

## 4 数据库架构

- 主库 PostgreSQL 16.16（容器卷 `gdmp_pg2`/`gdmp_pg3`，驱动 42.7.3，schema `gdmp`）；支持多库（MySQL/Oracle/Kingbase/DM/HighGo/MongoDB 驱动）。
- 表由 `GdmpTableMigrate` 在启动时维护（已存在 `Daos.migration` 幂等 ALTER，缺失 `dao.create`）；手工改表/索引需谨慎；pkg 仅建默认索引。
- 业务数据、应用元数据、流程状态均在 DB；应用与 DB 回滚不可互逆（R7）。
- 连接池 Druid 1.2.28（`maxActive/initialSize/maxWait/testWhileIdle` 等配置示例，现场值 PENDING）。

## 5 缓存与消息中间件

- 缓存：Hazelcast 3.12.13（`gdmp.cluster.enabled=false` 默认单实例、mode 0、port 7800、heartbeat/work.thread.size 配置示例）。
- MQ：ActiveMQ 5.16.8（`jms.url` 必填、workflow 队列、`scheduledTask.event.queue` 等）；文档另记 Artemis 2.17.0/Hawtio，与 WAR 关系 PENDING。
- 调度：Quartz 2.3.2（`threadCount=10`、`RAMJobStore`、misfireThreshold 示例）；定时脚本崩溃后脚本仍执行的队列处置需审批。

## 6 部署拓扑

- 单实例/双机/分布式集群/容器 k8s；双机 Nginx SLB；双实例 + Hazelcast。
- 端口映射：app `8080–8089 ↔ 3280–3289`、DB `5432–5441`、Portainer `9001`；目录 `/home/data/pgsql/data/<port>`、`/home/docker/<dk>-<pg>`。
- 发布：WAR → `webapps/ROOT`；`application-default.properties` 必填 `db.type`/`druid.*`/`jms.url`；License 机器码绑定；`/root/.gdmp/license.key`。
- 具体现场拓扑 `<占位符，来自现场台账>`；不写具体内网 IP。

## 7 网络与安全边界

- 文档站与产品后台分离；产品入口 HTTPS/HTTP 按环境注入；9191 仅文档站。
- 安全：统一登录 + RBAC + 数据范围 + 操作/登录审计；错误码 1000/7001/7002/7100/7200/8001；License。
- 传输加密（RSA/SM2/AES128 文档；`transport-encryption.properties` 默认关闭）；`transport.encryption.publicKey`。
- 不暴露内网/凭据；不开放未授权 SSH/RDP；不建与平台权限脱节的远程执行通道。
- 现场安全配置 `session.timeout`、`contentSecurityPolicy.*`、CORS、frame.options、`disableToken`、`tokenAfterPrefix` 等为 PENDING。

## 8 平台架构基线（版本坐标）

| 项 | 基线 | 状态 |
|---|---|---|
| 知识包版本 | gdmp-master 1.x（见 VERSION） | VERIFIED |
| 产品坐标 | commit `31e1f537`，commit-time 2026-09-02 | VERIFIED（HTTP+文档）；运行时 PENDING |
| 介质 | `AI_ROOT_20260902.war`、`AI_ROOT_20261117.war`（407MB） | CODE_DERIVED |
| 文档站 | Hugo + Caddy，独立于产品 | VERIFIED |

## 9 版本差异报告

### 9.1 已知介质差异：`AI_ROOT_20260902` → `AI_ROOT_20261117`（CODE_DERIVED，随包文档实测）

- `fastjson2` 2.0.64 → 2.0.66；`hutool-all` 5.8.47 → 5.8.48。
- `webmagic 0.7.3` 在 0901 基线有、1117 `WEB-INF/lib` 未见；业务是否依赖 `PENDING`。
- 对应产品 commit 31e1f537（2026-09-02）；1117 基线日期为文档口径。

### 9.2 升级兼容性检查域（每次升级生成 Compatibility Report）

平台版本 · JDK · Spring Boot · 数据库 · 应用 · 组件 · 工作流 · 数据模型 · 权限 · 第三方接口（十项，见 `examples/compatibility-matrix.md` + `scripts/compat/check.py`）。

### 9.3 已知升级后现象（文档记录，PENDING 复现验证）

`relation already exists` / exit 255；`GdmpTableMigrate` 中间态；`值太长了(128)` → `app_to_logon_pic` 扩 `varchar(4000)`；升级后表格不显示复选框（需 Mongo 脚本，内容 PENDING）；登录 400/解密失败；pkg 手工索引不导出。

### 9.4 版本差异缺口

- 无源码仓库 → 源码级 diff 受阻；差异仅覆盖 WAR jar 文件名/配置文档层。
- 具体平台版本号未识别，以 commit + 台账为准。

## 10 自动化基线采集

`python3 scripts/platform_baseline/collect.py`（只读；不输出任何配置值/凭据；本机无 GDMP 时输出 PENDING）。
