# 通过 WebUI 使用 nanobot

nanobot 的浏览器工作台支持持久对话、可见的执行过程、工作区管理、Apps、MCP 预设、Skills、设置和 Automations。

## 完成后你会得到什么

- 本地浏览器工作台
- 一个可以持续使用的聊天会话
- 显示消息、工具调用和文件修改差异的活动时间线
- 连接 Gateway 的 WebSocket 通道

## 适用场景

如果希望通过浏览器而不是终端使用 Agent，或需要处理项目、附件、模型切换、工作区、Apps、Skills 和定时自动化，可以从 WebUI 开始。

## 开始之前

尚未安装或无法收到回复时，先完成[快速开始](../getting-started/quick-start.md)。已有正常工作的 WebUI 或 CLI 会话时，继续使用同一实例，不需要重新安装或启动第二个 Gateway。

发布的 Wheel 已包含 WebUI 资源。只有修改前端时才需要 `webui/` 源码目录。

## 最小可用示例

```bash
nanobot webui
```

启动器会检查设置，在得到确认后启用本地 WebSocket 渠道、启动 Gateway 并打开浏览器。

nanobot 修改文件后，活动时间线可以显示增删行数、统一差异和用于只读预览的 **Open file** 操作。在 **Default Permission** 下，预览范围仅限所选工作区和实例的媒体目录；使用 **Full Access** 时，可以在 Gateway 允许的范围内预览其他文件。支持的格式和大小限制见[文件与图表预览](../getting-started/webui.md#file-and-diagram-previews)。

## 浏览器通知

工作台在后台时，浏览器通知可以提醒任务完成、失败或需要关注。点击通知可返回对应对话。

1. 打开 **Settings → Notifications**。
2. 开启 **Browser notifications**，允许浏览器提出的通知权限请求。
3. 点击 **Test notification** 测试；如果没有出现，检查站点权限、系统通知设置和勿扰模式。
4. 需要页面提示音时，单独开启 **Completion sound**。

保持页面打开且连接正常，并使用 HTTPS 或 localhost。在 iPhone 或 iPad 上，从主屏幕打开网页应用。如果浏览器无法开启通知，按照设置页显示的提示处理。

## 长期使用建议

- 运行 `nanobot webui --detach`，可打开经过身份验证的工作台，并在启动器退出后保持 Gateway 运行。普通 WebUI 地址不会让新浏览器自动登录；手动打开时使用启动器输出的完整登录链接。
- 使用 `nanobot gateway status`、`logs`、`restart` 和 `stop` 管理后台 Gateway。
- 超出 localhost 范围开放 WebUI 前，设置令牌签发密钥，并检查工作区与工具访问权限。

## 安全提醒

- 首次运行的 WebUI 默认绑定 `127.0.0.1`。
- 未明确设计访问控制前，不要向局域网或公网开放工作台。
- 邀请其他用户前，先将文件和 Shell 工具限制在工作区范围。

## 排查问题

- WebUI 由 WebSocket 渠道提供，默认端口为 `8765`。
- Gateway 健康检查端点与浏览器界面分开。
- 页面能打开但无法聊天时，使用 `nanobot agent -m "Hello!"` 检查模型提供商设置。

## 继续阅读

- [WebUI 完整指南](../getting-started/webui.md)
- [快速开始](../getting-started/quick-start.md)
- [WebSocket 协议](../advanced/websocket.md)
- [配置参考](../use-nanobot/configuration.md)
