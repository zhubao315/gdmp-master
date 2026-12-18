# 受限 SSH 部署通道运行手册（secure-deploy-channel）

> GDMP 运维**知识包**流程文档；GDMP 无 AI Agent/Skill 运行时（见 `audit/gdmp-skill-runtime-audit.md`），本包不被 AI 自动加载执行。
> 本手册描述如何把「部署/启动/停止/状态」能力面**安全地**暴露给 AI Agent 或自动化系统：不开放 shell、不开放任意命令，只开放白名单动作。
> 生产默认只读；部署属变更，须审批（`<审批单号>`）、先 dry-run、先备份。证据状态：已验证 / 文档推导 / 待确认 / 不适用。
> 容器命名规则见 `references/container-naming.md`；多实例编排背景见 `runbooks/deploy.md`。

## 1 适用版本

- 知识包 `gdmp-master 2.1.0`（本通道模型与命名派生于 2026-12-18 在 192.168.1.3 宿主实测验证，VERIFIED；含 alpine/busybox 目标容器验证）。
- 平台版本坐标同 `runbooks/deploy.md` §1（观测 commit `31e1f537…`，具体版本号待确认）。
- 依赖组件：OpenSSH Server（支持 `command=`/`from=` 强制项）、Docker、bash 或 busybox sh（控制器逻辑须 sh 兼容）。
- 不适用：Windows 目标（未验证，PENDING）；需要交互 shell 的运维场景（本通道刻意不提供）。

## 2 适用环境

- Linux 宿主 + Docker；为部署单独建**专用低权账号**（示例 `gdmp-deploy`，加入 `docker` 组，**密码登录锁定**，仅密钥认证）。
- 控制器脚本 root 所有（`root:root`，`755`），置于 PATH 之外的固定路径（示例 `/usr/local/libexec/gdmp-deploy.sh`），防止低权账号篡改。
- 调用方（AI Agent 沙箱/自动化节点）来源网段固定（示例 `172.30.240.0/24`），在 `authorized_keys` 用 `from=` 限制。
- 实例号按 `references/container-naming.md` 从宿主 IP 运行时派生；通道白名单只接受派生结果，不接受任意输入。

## 3 风险分级

- **HIGH**：`deploy`（创建容器、初始化数据库、发布应用）——须审批单 + 备份 + dry-run。
- **MEDIUM**：`start`/`stop`（启停容器，数据保留）——须审批；`stop` 前确认无进行中的业务事务。
- **LOW**：`status`（只读状态与健康探测）——默认允许。
- 通道本身的配置变更（authorized_keys、控制器脚本、白名单）属 HIGH：只在宿主 root 下操作，改后须复核字节级一致性（sha256）。

## 4 前置条件

1. 审批单号 `<审批单号>`；变更窗口与回滚点已确认。
2. 备份：WAR/镜像/数据目录已备份（`runbooks/backup-restore-drill.md`）；控制器脚本旧版本已留备份（带时间戳后缀）。
3. dry-run：只读动作（`status`）先行验证通道连通与白名单行为。
4. 密钥管理：调用方私钥权限 `0600`，只存于沙箱/宿主受控路径；口令类凭据只经 stdin/环境变量，**严禁**出现在命令行参数、日志、文件中。
5. 审计落点确认：脚本日志文件 + syslog 双审计可写。

## 5 诊断步骤（只读先行）

1. 核对 `authorized_keys` 条目四要素：`from=<网段>`、`command=<控制器绝对路径>`、`no-pty`、`no-agent-forwarding,no-x11-forwarding,no-port-forwarding`（可按需再加 `no-user-rc` 等）。
2. 核对专用账号状态：密码字段为锁定（`!`/`*`）、属组含 `docker`、shell 可用但无交互入口。
3. 核对控制器：`root:root 755`；`sh -n` 语法检查；动作/实例白名单段存在且为 fail-closed（派生失败即拒绝）。
4. 用只读动作探活：`status`（缺省实例）应返回派生实例号与端口映射，而非 shell。
5. 检查审计日志追加正常（每次允许/拒绝均留痕）。

## 6 操作命令（来自技能，执行前逐条干跑）

以下均为占位符形式；`<KEY>`=调用方私钥路径，`<HOST>`=目标宿主，`<USER>`=专用账号。

```text
# 通道调用形态（强制命令自动执行控制器，前两词为 动作 [实例号]）
ssh -i <KEY> -o BatchMode=yes <USER>@<HOST> "status"
ssh -i <KEY> -o BatchMode=yes <USER>@<HOST> "deploy"        # 缺省=主实例（派生 <IP段>80）
ssh -i <KEY> -o BatchMode=yes <USER>@<HOST> "stop <实例号>"  # 实例号须命中派生白名单

# authorized_keys 条目形态（宿主 root 下维护；公钥带可识别标记便于吊销）
from="<调用方网段>" command="/usr/local/libexec/gdmp-deploy.sh",no-pty,no-agent-forwarding,no-x11-forwarding,no-port-forwarding ssh-ed25519 AAAA... <标记>

# 远程首部署（宿主侧运维工具，口令仅经 stdin）：一次性公钥引导 → 之后全密钥认证
# 工具流程：preflight（docker/unzip/python3/curl、磁盘余量、端口空闲）→ 口令登录注入公钥（带标记）
#          → 验证密钥认证 → 下发适配控制器 → 远程执行 deploy（不带实例号，目标自派生）→ 健康等待
# 吊销：按标记删除 authorized_keys 对应行（或工具 revoke 子命令）
```

- 控制器动作白名单仅 `deploy|start|stop|status`；实例白名单仅本机 IP 派生的 `<段>80|<段>81`；其它动作/实例/参数一律拒绝并双审计留痕。
- 跨服务器部署时**不要**在工具侧写死实例号：控制器副本在目标机上按目标 IP 自派生（命名规则见 `references/container-naming.md`）。

## 7 预期结果

- 白名单四动作按语义执行；`status` 输出实例号/端口/容器健康。
- 任何非白名单输入（任意命令、`rm`、路径穿越、未知实例号）被拒绝，退出码非 0，且脚本日志 + syslog 各留一条记录。
- 调用方拿不到交互 shell、端口转发、X11、agent 转发。
- IP 派生失败（如容器内无可用 IP 源）时控制器 fail-closed 拒绝运行，而非回退到默认值。

## 8 成功判据

1. E2E：经真实调用方（如 AI Agent 沙箱）走通道完成 `status`/`deploy`/`stop`/`start` 全循环，输出与预期一致。
2. 注入拒绝：任意命令、未知实例号、旧命名（与派生规则不符者）全部被拒且留痕。
3. fail-closed：在无 IP 派生源的环境（受限 PATH 容器）中运行被拒绝。
4. 兼容性：目标为 busybox/alpine 时派生链回退（`hostname -i`/`ifconfig`/`/etc/hosts`）与动作解析均正常。
5. 吊销演练：按标记移除公钥后，原调用方立即不可达；恢复注入后通道可用。
6. 口令零泄漏：引导阶段口令不出现在 argv、脚本日志、审计日志（grep 复核）。

## 9 故障处理

- **派生失败（fail-closed 拒绝）**：按可信源链逐项排查——`ip route get` src → `hostname -I` → `hostname -i` → `ifconfig` → `/etc/hosts`；容器场景确认网络命名空间内有非 127.* 地址。
- **密钥认证失败**：核对 `authorized_keys` 四要素与权限（`~/.ssh` 700、文件 600）；必要时重新引导注入。
- **动作被拒但输入合法**：核对实例号是否为**本机**派生值（跨机复制命令是最常见原因——实例号随宿主 IP 段变化）。
- **控制器被改/权限漂移**：立即以备份恢复并复核 sha256；排查专用账号与 docker 组权限面。
- **审计缺失**：确认日志路径可写、syslog 服务运行；审计缺失期间暂停通道（吊销→修复→恢复）。

## 10 回滚

- **通道级**：删除带标记的 `authorized_keys` 行 → 调用方立即失效（最快止血）；控制器恢复备份版本；必要时锁定专用账号。
- **应用级**：`stop` 保留数据；应用回退用旧 WAR/镜像重发（`runbooks/rollback.md`）。
- **数据级**：DB 回滚与应用回滚**分离**，不得默认旧代码可访问新数据结构（`ENGINEERING_STANDARDS.md`）。
- 回滚后复跑 §5 诊断步骤确认通道状态与审计完整。

## 11 记录和验证

- 双审计：`/var/log/gdmp-deploy.log`（脚本追加）+ syslog（`logger -t gdmp-deploy`）；允许与拒绝均须留痕。
- 变更记录八字段入 `examples/change-record.md`；审批单号、备份位置、回滚点、验收记录齐全。
- 每次通道/控制器变更后：sha256 复核字节一致 + 复跑 §8 判据 2/3（拒绝与 fail-closed）作为回归。
- 验证结论按六态标注写入本节；未实测项保持 PENDING/NOT_TESTED，不得写 PASS。
