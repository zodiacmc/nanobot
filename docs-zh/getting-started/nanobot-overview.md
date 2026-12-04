# 介绍

第一次使用 nanobot 时，不必先读完所有文档。先让它正常回复；之后可以直接告诉 nanobot 你要完成什么，也可以自己选择一篇任务指南。面向贡献者的源码设计和扩展资料放在本页末尾。

本文档对应 **nanobot 0.4.2**。用 `nanobot --version` 核对实际安装版本；如果使用旧版本，请从顶部版本菜单选择对应文档。

WebUI 已有对应设置时，优先使用图形界面。无头部署或通过代码管理配置时，再展开 **Manual configuration**（手动配置）。没有图形入口的设置会直接给出配置方法。

## 从这里开始

| 你的情况 | 建议先读 | 完成标志 |
| --- | --- | --- |
| 还不熟悉终端、Python 或 API Key | [零基础入门](start-without-technical-background.md) | 能在浏览器中发送 `Hello!` 并收到回复 |
| 可以独立执行命令 | [安装与快速开始](quick-start.md) | `nanobot status` 显示正常，并能从 WebUI 或 CLI 收到一次回复 |
| nanobot 无法启动 | [故障排查：安装问题](../advanced/troubleshooting.md#installation-problems) | 能启动 nanobot，或知道下一步要修复什么 |
| 浏览器或聊天应用能打开，但 nanobot 不回复 | [模型问题](../advanced/troubleshooting.md#provider-and-model-problems)、[WebUI 问题](../advanced/troubleshooting.md#webui-problems)或[聊天应用问题](../advanced/troubleshooting.md#chat-app-problems) | 能收到回复，或找到具体的下一步处理方法 |

第一次运行时，建议按下面的顺序来：

1. 安装 nanobot。
2. 在全新的本地桌面安装中，让安装程序打开 `nanobot webui`。
3. 在 **Settings → Models** 中配置 Provider 和模型。
4. 先发送一句 `Hello!`，确认能收到回复，再配置其他能力。

大多数人第一次使用时都不必手写 JSON。WebUI 会处理 Provider、模型和本地浏览器的初始设置。SSH、无头环境、已有配置和旧版本安装仍可使用 `nanobot onboard --wizard` 作为终端备用方案。进入 WebUI 后，在 **Settings** 中管理模型和内置能力，在 **应用 → 聊天平台** 中连接聊天应用，在 **Apps** 中管理 Agent Plugin、CLI App 和 MCP 集成。

## 收到第一条回复之后

如果安装中提供并启用了内置的 `nanobot-document` 技能，你可以在对话中询问功能、配置或错误，nanobot 会查阅随安装附带的文档。在同一条消息里说明当前设置和一个明确目标；示例和显式调用技能的方法见[继续与 nanobot 对话](quick-start.md#continue-with-nanobot)。技能会按需引用下面的任务指南和参考文档。

如果你更喜欢自己阅读，可以从下面选择任务指南。需要查询精确字段、默认值、命令或协议时，再打开参考文档。

## 添加一项能力

按你接下来想做的事情选择指南：

| 你想完成的事情 | 对应指南 |
| --- | --- |
| 熟悉浏览器工作台 | [WebUI](webui.md) |
| 连接 Telegram、Discord、Slack、飞书、微信、Email 或其他聊天应用 | [聊天应用](chat-apps.md) |
| 选择托管模型、OAuth 模型、企业模型或本地模型 | [Provider 配置手册](../use-nanobot/provider-cookbook.md) |
| 为模型增加故障切换 | [配置模型回退](../guides/configure-model-fallback.md) |
| 启用网页搜索 | [配置网页搜索](../guides/configure-web-search.md) |
| 管理 Agent Plugin、CLI App 或 MCP 集成 | [WebUI Apps](webui.md#apps) |
| 添加 MCP 工具服务器 | [配置 MCP 工具](../guides/configure-mcp-tools.md) |
| 生成图片 | [图像生成](../use-nanobot/image-generation.md) |
| 定时执行任务或创建本地触发器 | [自动化](../use-nanobot/automations.md) |
| 理解并管理长期记忆 | [记忆](../use-nanobot/memory.md) |
| 让 nanobot 持续运行 | [部署](../advanced/deployment.md) |
| 分开运行多个机器人或工作区 | [多实例](../advanced/multiple-instances.md) |
| 从 Python 调用 nanobot | [Python SDK](../advanced/python-sdk.md) |

如果你更喜欢短一些、以结果为目标的操作步骤，可以浏览[任务指南索引](../guides.md)。

## 日常使用与维护

| 你需要查什么 | 对应文档 |
| --- | --- |
| CLI 命令和参数 | [CLI 参考](../use-nanobot/cli-reference.md) |
| 更新安装或恢复中断的升级 | [升级与恢复](../advanced/updating.md) |
| 聊天中的斜杠命令 | [聊天命令](../use-nanobot/cli-commands.md) |
| 用通俗语言了解配置、工作区、网关、会话、工具和记忆 | [核心概念](../use-nanobot/concepts.md) |
| Provider 与模型的匹配和选择方式 | [Provider 与模型](../use-nanobot/providers-and-models.md) |
| 排查配置或运行中的问题 | [故障排查](../advanced/troubleshooting.md) |
| 较早的开发进展 | [发布归档](../advanced/release-archive.md) |

## 参考资料

明确要配置的内容后，再用参考文档查找具体选项：

| 领域 | 参考文档 |
| --- | --- |
| 所有配置字段及其默认值 | [配置](../use-nanobot/configuration.md) |
| Provider 和模型的行为 | [Provider 与模型](../use-nanobot/providers-and-models.md) |
| 聊天渠道的前提条件和手动 JSON 配置 | [聊天应用](chat-apps.md) |
| WebSocket 认证与通信协议 | [WebSocket](../advanced/websocket.md) |
| Python SDK 的类、事件、会话和钩子 | [Python SDK](../advanced/python-sdk.md) |
| 运行时自检与调优 | [My Tool](../use-nanobot/my-tool.md) |

配置示例通常是要合并到 `~/.nanobot/config.json` 的片段，不是用于覆盖整个文件的完整配置。文档使用 camelCase，因为 nanobot 写出的配置采用这种形式。不要把真实 API Key、机器人令牌或密码贴到 issue 或公开日志里。

## 扩展或参与贡献

以下资料解释实现和扩展方式。安装或日常使用 nanobot 不需要先阅读它们。

| 目标 | 资料 |
| --- | --- |
| 理解模块职责和运行流程 | [架构](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/docs/architecture.md) |
| 搭建开发环境 | [开发指南](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/docs/development.md)和 [CONTRIBUTING.md](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/CONTRIBUTING.md) |
| 添加聊天渠道包 | [渠道包指南](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/docs/channel-package-guide.md) |
| 构建 WebUI 源码 | [WebUI 开发](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/webui/README.md) |
| 修改升级接口、执行流程或恢复机制 | [升级协议](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/docs/update-protocol.md) |
| 准备和发布版本 | [发布检查清单](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/docs/releasing.md) |

如果命令或界面与文档不符，请[提交 issue](https://github.com/HKUDS/nanobot/issues)，注明 nanobot 版本、操作系统和需要修正的页面。
