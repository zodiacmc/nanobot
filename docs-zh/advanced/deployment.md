# 部署 nanobot

本页帮助你让已经能正常回复的智能体持续在线；新的无头服务器也可以直接从 [Docker 配置](#docker-compose)开始。已有模型配置可通过一次正常的 WebUI 回复验证；终端和容器部署适合用 CLI 检查。部署让 WebUI、聊天应用、Heartbeat、Dream、Cron 任务和渠道连接保持运行。

## 部署前检查

将部署设为常驻前，请逐项检查。新的容器主机应在完成下文初始化后，在容器内检查：

| 检查 | 为什么重要 |
| --- | --- |
| `nanobot status` 显示预期配置和工作区 | 确认进程将读取你准备运行的实例 |
| `nanobot agent -m "Hello!"` 能正常回复 | 在引入服务层前，确认安装、配置、Provider、模型和工作区写入正常 |
| 密钥存放在环境变量或受保护的配置文件中 | API Key、机器人令牌、OAuth 状态和聊天凭据不应被所有用户读取 |
| 当前配置目录（包括 `sessions/`）和工作区持久保存 | 会话跟随 `--config`；记忆、生成文件和工作区身份标记跟随工作区 |
| 渠道访问控制经过明确设置 | 开放机器人前，使用 `allowFrom`、配对、WebSocket `token`/`tokenIssueSecret` 或私有测试渠道 |
| 已规划端口 | gateway 健康检查默认仅本机 `127.0.0.1:18790`，WebUI/WebSocket 默认 `8765` |
| 日志容易查看 | 排查启动时，可用 `docker compose logs`、`journalctl`、LaunchAgent 日志文件或 `nanobot gateway --verbose` |

直接编辑 `config.json` 后，请重启部署的进程。常驻进程在启动时读取配置。

## 选择运行方式

| 方式 | 适合场景 | 状态位置 | 首次检查 |
| --- | --- | --- | --- |
| Render | 一键托管 gateway 和 WebUI | `/home/nanobot/.nanobot` 的持久磁盘 | [部署到 Render](#render) |
| Docker Compose | Linux 服务器或工作站上的可重复容器部署 | 将 `~/.nanobot` 挂载到 `/home/nanobot/.nanobot` | `docker compose run --rm nanobot-cli agent -m "Hello!"` |
| Docker CLI | 手动容器测试或简单单机部署 | 将 `~/.nanobot` 挂载到 `/home/nanobot/.nanobot` | `docker run -v ~/.nanobot:/home/nanobot/.nanobot --rm nanobot status` |
| systemd 用户服务 | 自动启动、失败后重启的 Linux gateway | 默认使用主机用户的 `~/.nanobot`，也可显式指定路径 | `systemctl --user status nanobot-gateway` |
| macOS LaunchAgent | 登录后自动启动的 macOS gateway | 默认使用主机用户的 `~/.nanobot`，也可在 plist 中指定路径 | `launchctl list |

## Render

无需自行管理服务器即可在线运行 nanobot。Blueprint 将 gateway 和内置 WebUI 一起部署，通过持久磁盘让会话、记忆和聊天历史在重启后保留。

> [!IMPORTANT]
> 此方案需要付费 Render 服务，因为免费层不提供持久磁盘。设置时提供 `ANTHROPIC_API_KEY`，并将 `NANOBOT_WEB_TOKEN` 设为强随机密码，例如使用 `openssl rand -hex 32` 生成。

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/HKUDS/nanobot)

[查看部署 Blueprint](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/render.yaml)

### 首次部署

1. 点击 **Deploy to Render**，登录后检查 Blueprint。它创建一个 Starter Web 服务和一块 1 GB 持久磁盘。
2. 填写 `ANTHROPIC_API_KEY`。将 `NANOBOT_WEB_TOKEN` 设为新的随机值，并存进密码管理器，这是公网 WebUI 的登录密码。
3. 创建 Blueprint，等待服务状态变为 **Live**。首次构建可能需要几分钟。
4. 打开生成的 `onrender.com` URL。看到 **Authentication required** 表示 gateway 已在运行，输入同一个 `NANOBOT_WEB_TOKEN` 即可进入 WebUI。

模型 API Key 用于 nanobot 调用 Anthropic。Web 令牌只保护此部署的访问，不要将它分享在 issue、截图或聊天中。

### 更新与数据

Blueprint 关闭自动部署，避免上游仓库变化意外重启智能体。更新时，在 Render Dashboard 打开服务，选择 **Manual Deploy → Deploy latest commit**。

持久磁盘在重启和更新后保留 `config.json`、会话、记忆、WebUI 历史、Cron 状态、媒体和日志。只有 `config.json` 不存在时才会初始化，因此之后在 WebUI 中修改的设置不会在每次启动时被覆盖。

部署失败时，先打开服务的 **Logs** 页面。缺少模型密钥会导致启动后的 Provider 请求失败；Web 令牌不正确则会让你停留在认证页面。

## Docker

> [!TIP]
> `-v ~/.nanobot:/home/nanobot/.nanobot` 将本机配置目录挂载到容器，使配置和工作区在容器重启后保留。容器以非 root 用户 `nanobot`（UID 1000）运行，从 `/home/nanobot/.nanobot` 读取配置。请始终挂载到 `/home/nanobot/.nanobot`，而不是 `/root/.nanobot`。出现 **Permission denied** 时，先在主机修正所有权：`sudo chown -R 1000:1000 ~/.nanobot`；也可以传入 `--user $(id -u):$(id -g)` 匹配主机 UID。Podman 用户可以使用 `--userns=keep-id`。
>
> [!IMPORTANT]
> 官方 Docker 用法目前是使用本仓库的 `Dockerfile` 自行构建。HKUDS/nanobot 不维护或验证第三方命名空间的 Docker Hub 镜像；除非信任发布者，否则不要向其中挂载 API Key 或机器人令牌。

> [!IMPORTANT]
> `config.json` 中 gateway 和 WebSocket 渠道默认绑定 `host: "127.0.0.1"`，由 `nanobot/config/schema.py` 定义。Docker 的 `-p` 转发无法访问容器回环接口，因此使用已有配置或手动 Docker 命令时，如需从主机或局域网访问开放端口，须在启动前将 `~/.nanobot/config.json` 中两处绑定设为 `0.0.0.0`。下文 Compose 的首次启动会自动配置。通过 Docker 提供内置 WebUI 时，WebSocket 需绑定外部接口，并用 `tokenIssueSecret` 保护引导登录：
>
> ```json
> {
>   "gateway": { "host": "0.0.0.0" },
>   "channels": {
>     "websocket": {
>       "host": "0.0.0.0",
>       "port": 8765,
>       "tokenIssueSecret": "your-secret-here"
>     }
>   }
> }
> ```
>
> WebSocket `host` 为 `0.0.0.0` 时，必须配置 `token`、`tokenIssueSecret` 或完整的 `trustedProxyAuth`，否则渠道拒绝启动。详见 [WebUI：局域网访问](../getting-started/webui.md#lan-access)。gateway 健康检查有意保持精简且不要求认证。容器将其绑定到 `0.0.0.0` 时，请只把 `18790` 发布到主机回环地址；远程健康监控入口应放在防火墙或反向代理后。如果其他主机必须直接探测，请将端口映射的 `127.0.0.1` 改为可信主机接口，并将入站流量限制为监控系统。

### Docker Compose

在新的 Linux 主机上安装 Git、Docker 和 Compose 插件，再获取仓库。不需要在主机安装 Python 或 nanobot：

```bash
git clone https://github.com/HKUDS/nanobot.git
cd nanobot
docker compose up -d
docker compose logs
```

首次启动时，Compose 创建 `~/.nanobot/config.json`，设置容器监听地址并生成 WebUI 密码。打开 `http://HOST:8765`，用首次启动日志中的密码登录，再在**设置 → 模型**中配置模型并发送测试消息。

首次启动前可以设置 `NANOBOT_WEB_TOKEN`，指定自己的 WebUI 密码。这不会修改已保存的凭据或监听地址。显式指定 `--config` 或 `-c` 会跳过默认初始化。复用已有配置时，请检查 [Docker 绑定与认证设置](#docker)。

配置和工作区保存在 `~/.nanobot` 挂载目录中。`agents.defaults.workspace` 应使用容器内路径，通常为 `~/.nanobot/workspace`，不要填写主机用户目录路径。其他配置中的 `${VAR}` 引用，需要在 CLI 和 gateway 服务中显式增加 `environment` 条目；Compose 不会转发任意主机环境变量。

CLI 命令不会初始化 Docker 服务。从终端配置时，运行 `docker compose run --rm nanobot-cli onboard --wizard`，并合并 [Docker 绑定与认证设置](#docker)。启动常驻网关前，用 `docker compose run --rm nanobot-cli agent -m "Hello!"` 验证。

默认镜像预装 WhatsApp 依赖。要把其他已启用渠道的依赖构建进镜像，可传入逗号分隔的 `NANOBOT_CHANNELS` 构建参数；不能访问 PyPI 的部署尤其建议这样做：

```bash
NANOBOT_CHANNELS=telegram,slack docker compose build
```

镜像中的 nanobot 虚拟环境由内置的非 root 运行用户（UID 1000）拥有。因此，未预装的已启用渠道可以在 gateway 启动时安装其清单声明的依赖。通过 `NANOBOT_CHANNELS` 重新构建可让安装结果可复现，不必依赖容器可写层。如果用不同的 `--user` 覆盖运行用户，请将所有已启用渠道都构建进镜像，因为该 UID 不一定拥有虚拟环境写权限。

```bash
curl --fail http://127.0.0.1:18790/health
```

```bash
docker compose run --rm nanobot-cli agent -m "Hello!"   # run CLI
docker compose logs -f nanobot-gateway                   # view logs
docker compose down                                      # stop
```

打开 `http://HOST:8765`，在提示时输入配置的 `tokenIssueSecret`。远程主机应只允许预期网络访问，也可使用 SSH 隧道（`ssh -L 8765:127.0.0.1:8765 user@HOST`），再在本机打开 `http://127.0.0.1:8765`。健康检查只证明进程可达；请发送一条浏览器消息，同时验证模型和 WebUI。

默认 Compose 文件移除除 `CHOWN`、`SETUID`、`SETGID` 之外的所有 Linux capability；root 入口需要这三项来修正挂载目录所有权并切换到 UID 1000。它也启用 `no-new-privileges`，防止非 root 进程通过 setuid 程序或文件 capability 重新获取这些启动权限。Docker 默认 AppArmor/seccomp 配置保持启用。如果在 `~/.nanobot/config.json` 中显式设置了 `"tools.exec.sandbox": "bwrap"`，启动容器时请加入 bwrap 覆盖文件：

```bash
docker compose -f docker-compose.yml -f docker-compose.bwrap.yml up -d nanobot-gateway
docker compose -f docker-compose.yml -f docker-compose.bwrap.yml run --rm nanobot-cli agent -m "Hello!"
```

此覆盖文件增加 `CAP_SYS_ADMIN`，并关闭容器的 AppArmor/seccomp 限制，使 bubblewrap 可以创建嵌套命名空间，同时保留 `no-new-privileges`。主机仍须允许非特权用户命名空间，覆盖文件不能绕过主机级限制。只有启用 bwrap 沙箱时才使用。

### Docker CLI

```bash
# Build the image
docker build -t nanobot .

# Or preinstall a regular Python extra such as Bedrock support
docker build --build-arg NANOBOT_EXTRAS=bedrock -t nanobot .

# Or preinstall dependencies for a specific set of channels
docker build --build-arg NANOBOT_CHANNELS=telegram,slack -t nanobot .

# Initialize config (first time only)
docker run -v ~/.nanobot:/home/nanobot/.nanobot --rm nanobot onboard

# Merge model/provider and Docker bind/auth settings as described above.
vim ~/.nanobot/config.json

# Verify the configuration and model before running the persistent gateway.
docker run -v ~/.nanobot:/home/nanobot/.nanobot --rm nanobot status
docker run -v ~/.nanobot:/home/nanobot/.nanobot --rm nanobot agent -m "Hello!"

# Run gateway (connects to enabled channels, e.g. Telegram/Discord/Mochat).
# `-p 8765:8765` exposes the WebSocket channel / WebUI alongside the gateway
# health endpoint on 18790.
docker run \
  --cap-drop ALL \
  --cap-add CHOWN --cap-add SETGID --cap-add SETUID \
  --security-opt no-new-privileges:true \
  -v ~/.nanobot:/home/nanobot/.nanobot \
  -p 127.0.0.1:18790:18790 -p 8765:8765 \
  nanobot gateway

# If `tools.exec.sandbox: "bwrap"` is enabled, run with the extra permissions
# bubblewrap needs for nested namespaces. Without them, `bwrap` may exit with
# `clone3: Operation not permitted`.
docker run \
  --cap-drop ALL \
  --cap-add CHOWN --cap-add SETGID --cap-add SETUID --cap-add SYS_ADMIN \
  --security-opt no-new-privileges:true \
  --security-opt apparmor=unconfined \
  --security-opt seccomp=unconfined \
  -v ~/.nanobot:/home/nanobot/.nanobot \
  -p 127.0.0.1:18790:18790 -p 8765:8765 \
  nanobot gateway

# Or run a single command
docker run -v ~/.nanobot:/home/nanobot/.nanobot --rm nanobot agent -m "Hello!"
docker run -v ~/.nanobot:/home/nanobot/.nanobot --rm nanobot status
```

### Cloudflare Tunnel 与 Cloudflare Access

在 nanobot 前运行本地 `cloudflared` 时，Cloudflare Access 可以先认证用户，再转发请求并添加 `Cf-Access-Jwt-Assertion`。只有直接 TCP 对端是隧道进程且断言非空时，才启用可信代理免令牌模式：

```json
{
  "gateway": { "host": "127.0.0.1" },
  "channels": {
    "websocket": {
      "host": "127.0.0.1",
      "port": 8765,
      "publicWsUrl": "wss://nanobot.example.com/",
      "trustedProxyAuth": {
        "trustedPeerCidrs": ["127.0.0.1/32", "::1/128"],
        "assertionHeader": "Cf-Access-Jwt-Assertion"
      }
    }
  }
}
```

这要求同时满足两项：可信的直接回环对端，**以及**非空的 Cloudflare Access 断言。仅匹配可信 CIDR 不能绕过认证。此流程中，`/webui/bootstrap` 返回连接元数据，不返回引导令牌或 REST API 令牌；代理断言直接授权 WebSocket 握手和 REST 请求。

隧道发送源站 Host 请求头（例如 `127.0.0.1:8765`）时，请将 `publicWsUrl` 设为浏览器可访问的 `wss://` 端点，否则 WebUI 可能直接连接回环地址。断言请求头必须由 Cloudflare Access 在认证后生成；`Host`、`Forwarded`、`X-Forwarded-*`、`X-Real-IP`、`CF-Connecting-IP` 等路由或客户端元数据请求头不能用作 `assertionHeader`。nanobot 信任该断言，但不对 JWT 做密码学验证，因此请正确配置隧道和 Access 策略，不要将 nanobot 监听器直接暴露给不可信客户端。转发的客户端请求头不能建立代理信任。

## 将已有 gateway 交给系统服务

安装系统服务前，先完成正在运行的工作，关闭可能启动另一 gateway 的 WebUI/TUI 启动器。停止现有实例：已记录的后台 gateway（包括通过 `/detach` 保留的实例）使用 `nanobot gateway stop`；前台 gateway 在对应终端按 Ctrl+C。自定义实例的停止、状态和服务安装命令须使用同一组 `--config`、`--workspace` 参数。

服务安装器不会接管现有独立进程。两个进程使用同一端口，会导致新服务启动失败。如果系统服务已经拥有该实例，请通过对应服务管理器操作，不要另外启动进程。

## Linux 服务

使用 systemd 用户服务运行 gateway，使其自动启动并在失败后重启。如果已有实例在运行，先完成[现有 gateway 的交接](#switch-an-existing-gateway-to-a-service)。

先预览生成的服务单元：

```bash
nanobot gateway install-service --manager systemd --dry-run
```

安装、启用并启动：

```bash
nanobot gateway install-service --manager systemd
```

自定义实例使用与启动 gateway 相同的配置和工作区参数：

```bash
nanobot gateway install-service \
  --manager systemd \
  --name nanobot-telegram \
  --config ~/.nanobot-telegram/config.json \
  --workspace ~/.nanobot-telegram/workspace
```

常用操作：

```bash
systemctl --user status nanobot-gateway        # check status
systemctl --user restart nanobot-gateway       # restart after config changes
journalctl --user -u nanobot-gateway -f        # follow logs
nanobot gateway uninstall-service --manager systemd
```

安装器写入 `~/.config/systemd/user/nanobot-gateway.service`，执行 `systemctl --user daemon-reload`，启用并重启服务。它使用当前 Python 解释器执行 `python -m nanobot gateway --foreground`，因此服务与安装 nanobot 时使用同一个环境。

> \*\*注意：\*\*用户服务默认只在登录期间运行。要退出登录后继续运行，请启用 lingering：
>
> ```bash
> loginctl enable-linger $USER
> ```

## macOS LaunchAgent

希望登录后 `nanobot gateway` 持续在线、不必保留终端窗口时，可使用 LaunchAgent。如果已有实例在运行，先完成[现有 gateway 的交接](#switch-an-existing-gateway-to-a-service)。

先预览生成的 plist：

```bash
nanobot gateway install-service --manager launchd --dry-run
```

安装、加载、启用并启动：

```bash
nanobot gateway install-service --manager launchd
```

自定义实例：

```bash
nanobot gateway install-service \
  --manager launchd \
  --name nanobot-telegram \
  --config ~/.nanobot-telegram/config.json \
  --workspace ~/.nanobot-telegram/workspace
```

常用操作：

```bash
launchctl list | grep ai.nanobot.gateway
launchctl kickstart -k gui/$(id -u)/ai.nanobot.gateway
nanobot gateway uninstall-service --manager launchd
```

安装器写入 `~/Library/LaunchAgents/ai.nanobot.gateway.plist`，使用当前 Python 解释器执行 `python -m nanobot gateway --foreground`，并将 LaunchAgent 日志写入 `~/.nanobot/logs/`。

> \*\*注意：\*\*若启动提示“address already in use”，请先停止手动启动的 `nanobot gateway` 进程。
