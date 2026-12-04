# 自托管 AI Agent

本指南帮助你在自己的电脑或服务器上运行 nanobot。配置完成后，Gateway 可以为 WebUI、聊天渠道和自动化提供运行环境，也可以按需配置 API 集成。

## 完成后你会得到什么

- 由自己管理的 nanobot 配置与工作区
- 通过 `config.json` 连接的模型提供商
- 长期运行的 `nanobot gateway`
- 按需开放的浏览器、聊天平台与 API 入口

## 适用场景

希望自己管理 Agent 进程、工作区文件、记忆和模型密钥，或需要 Agent 在终端命令结束后继续工作时，选择自托管。

## 选择起点

\*\*已经在 WebUI 聊天：\*\*你已经拥有一个自托管 Agent 和正在运行的 Gateway。打开 **应用 → 聊天平台** 连接聊天平台，继续使用同一个 Gateway。希望关闭启动器后仍然运行时，按照[常驻 Gateway 设置](deploy-nanobot-gateway.md)操作。

\*\*第一次在桌面电脑安装：\*\*先完成[快速开始](../getting-started/quick-start.md)，在 **Settings → Models** 配置模型并发送 `Hello!`。浏览器收到正常回复即可确认设置成功，不需要再执行 CLI 测试或启动第二个 Gateway。

\*\*第一次在无界面服务器安装：\*\*按照 [Docker 部署](../advanced/deployment.md#docker-compose)，或[快速开始中的终端安装步骤](../getting-started/quick-start.md)安装到宿主机。安装常驻服务前，先确认所选模型提供商可以正常回复。

自托管意味着 Agent 运行环境与状态保存在自己的机器上；如果使用托管模型，提供商仍会收到提示词及其中包含的文件内容。需要本地推理时，参考 [Ollama 配置](../use-nanobot/provider-cookbook.md#recipe-ollama-local-model)。本地推理本身不会禁用能够访问网络的工具。

## 确认结果

在你准备使用的界面发一条测试消息，再确认关闭设置终端后网关仍在运行。

## 长期使用建议

- 需要在终端退出后继续运行时，使用 Docker、systemd 或 macOS LaunchAgent。
- 每个部署实例使用不同的配置路径、工作区路径和端口组。
- 将密钥放入环境变量，并确保启动服务时使用相同环境。
- 对 Gateway 或 API 进程设置健康检查，不要仅以聊天消息是否送达作为运行状态依据。

## 安全提醒

- 本地专用服务绑定到 `127.0.0.1`，除非明确需要对外开放。
- 将 OpenAI 兼容 API 绑定到对外接口前，先设置 API Key。
- 支持私聊的渠道优先使用配对，静态 `allowFrom` 白名单应保持严格。
- 启用 `tools.restrictToWorkspace`；Linux 上可为 Shell 执行启用 bubblewrap 沙箱。

## 排查问题

- 运行 `nanobot status` 时，使用与服务相同的 `--config` 和 `--workspace`。
- 排查渠道启动问题时，运行 `nanobot gateway --verbose`。
- WebUI、WebSocket 或 API 无法绑定时，检查端口冲突。

## 继续阅读

- [部署](../advanced/deployment.md)
- [多实例](../advanced/multiple-instances.md)
- [配置参考](../use-nanobot/configuration.md)
- [聊天应用](../getting-started/chat-apps.md)
