# 部署常驻 Gateway

Gateway 是 nanobot 长期运行的服务进程，为 WebUI 会话、聊天渠道、自动化、本地触发器、心跳任务、Dream 和 WebSocket 消息投递提供运行环境。

## 完成后你会得到什么

- 经过验证的 nanobot 配置
- 正在运行的 Gateway
- Docker、systemd 或 macOS LaunchAgent 部署方案

## 适用场景

当 nanobot 需要在单次 CLI 对话结束后继续工作时，使用常驻 Gateway。聊天平台、浏览器会话、后台自动化、本地触发器和服务端集成都依赖它保持在线。

## 从当前环境开始

如果 WebUI 已能正常回复，Gateway 就已经在运行。需要在关闭启动器后保持运行时，先关闭前台启动器，再将同一实例以后台模式启动：

```bash
nanobot gateway --background
nanobot gateway status
nanobot gateway logs
```

需要回到浏览器时运行 `nanobot webui`，它会连接已有的 Gateway。不要为同一实例再启动第二个前台 Gateway。

新主机选择其中一种安装路径：

- \*\*Docker：\*\*按照[容器初始化与验证](../advanced/deployment.md#docker-compose)操作。配置创建和模型验证都在容器内完成，不需要在宿主机另外安装 nanobot。
- \*\*宿主机安装：\*\*按照[快速开始](../getting-started/quick-start.md)操作。无界面机器使用 `nanobot onboard --wizard`，再用 `nanobot agent -m "Hello!"` 验证所选模型。

## 保持运行

后台模式只保证当前进程继续运行。要在重启机器后自动启动、故障后自动重启，选择 [Docker Compose](../advanced/deployment.md#docker-compose)、[systemd 用户服务](../advanced/deployment.md#linux-service)或 [macOS LaunchAgent](../advanced/deployment.md#macos-launchagent)。使用已经成功通过模型验证的配置和工作区；为该实例启动系统服务前，先停止手动管理的 Gateway。

仅在需要前台诊断时运行：

```bash
nanobot gateway --verbose
```

## 长期使用建议

- Linux 容器部署可使用便于重复配置的 Docker Compose。
- Linux 用户级服务可使用 systemd。
- macOS LaunchAgent 可以在登录后保持 Gateway 运行。
- 持久保存当前配置目录中的 `sessions/`，以及工作区、其中的 `.nanobot/workspace-id`、记忆文件、渠道登录状态和生成的文件。
- 编辑 `config.json` 后重启 Gateway。

## 安全提醒

- 对外开放前先规划端口：Gateway 健康检查默认 `18790`，WebUI/WebSocket 默认 `8765`.
- 分别为 WebUI 和 API 设置所需的令牌或密钥。健康检查端点没有身份验证，发布端口应保持在回环地址或受限监控网络内。
- 部署前明确设置聊天访问控制。
- 允许无人值守任务使用 Shell 时，使用 Docker 或 Linux 沙箱限制执行环境。

## 排查问题

- 状态检查与服务启动使用相同的 `--config` 和 `--workspace`。
- 使用 `docker compose logs`、`journalctl`、LaunchAgent 日志或 `nanobot gateway --verbose` 查看错误。
- Docker 端口映射无效时，确认容器内服务没有仅绑定容器的回环地址。

## 继续阅读

- [部署](../advanced/deployment.md)
- [多实例](../advanced/multiple-instances.md)
- [配置参考](../use-nanobot/configuration.md)
