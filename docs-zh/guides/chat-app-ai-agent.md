# 连接聊天应用

nanobot 可以作为自托管聊天机器人或 Agent 接入 Telegram、Discord、Slack、微信、Email、Mattermost 等平台。Gateway 接收消息、运行 Agent，再把回复发送回原渠道。

## 完成后你会得到什么

- 可正常工作的本地 Agent
- 一个已启用的聊天渠道
- 正在运行的 Gateway
- 配对审批流程或范围严格的静态白名单

## 适用场景

希望在用户已经使用的沟通场所访问 Agent 时，连接聊天应用，例如私聊、团队频道、群聊、邮件会话或 Bot 工作区。

## 开始之前

尚未安装或无法正常回复时，先完成[快速开始](../getting-started/quick-start.md)。已有正常的 WebUI 或 CLI 会话时，继续使用当前实例，不必重新安装或启动第二个 Gateway。

添加渠道前，先在 WebUI 发送 `Hello!`。再选择平台教程，准备 Bot 或账户：

- [Telegram](telegram-ai-agent.md)
- [Discord](discord-ai-agent.md)
- [Slack](slack-ai-agent.md)
- [飞书](feishu-ai-agent.md)
- [WhatsApp](whatsapp-ai-agent.md)
- [微信](wechat-ai-agent.md)
- [QQ](qq-ai-agent.md)
- [Email](email-ai-agent.md)
- [Mattermost](mattermost-ai-agent.md)

## 最小可用示例

使用渠道设置向导：

1. 准备平台 Token、登录状态、Webhook 或邮箱凭据。
2. 在 WebUI 打开 **应用 → 聊天平台**。
3. 选择平台并打开设置面板。
4. 填写凭据或完成扫码，按提示安装可选支持。
5. WebUI 要求时重启。
6. 发送一条私聊测试消息。
7. 支持私聊配对的渠道提出请求时，在 WebUI 中审批。

无界面或由部署系统管理的实例，可按照[聊天应用参考](../getting-started/chat-apps.md#manual-setup-pattern)手动配置。

需要从终端进一步确认时，检查状态：

```bash
nanobot channels status
```

`nanobot webui` 已经运行 Gateway。纯聊天或服务器部署可以直接启动：

```bash
nanobot gateway
```

直接管理 `config.json`，或需要平台专属高级设置时，使用完整的[聊天应用参考](../getting-started/chat-apps.md)。

## 长期使用建议

- 需要全天在线的聊天应用，将 Gateway 配置为常驻服务。
- 向繁忙频道开放 Bot 前，先使用仅提及回复的群聊策略。
- 排障时一次只配置一个渠道。
- 首次测试优先使用私聊；配对只在私聊中工作，群聊还涉及额外权限和会话路由。

## 安全提醒

- 优先配对或明确白名单；除非是有意开放的沙箱，否则不要使用 `allowFrom: ["*"]`。
- Bot Token 泄露到日志或共享文件后，及时轮换。
- 邀请其他用户前，检查文件、Shell 和网页工具权限。

## 排查问题

- `nanobot channels status` 没有对应渠道：通常是配置键或可选依赖缺失。
- 首次私聊返回配对码：在 WebUI 审批，或从获授权的聊天中使用 `/pairing approve <code>`。
- 收不到消息：检查运行中 Gateway 的日志，对照凭据、事件权限与白名单。重启诊断时使用 `--verbose`。
- 群聊回复不符合预期：检查对应渠道的群聊策略。

## 继续阅读

- [聊天应用](../getting-started/chat-apps.md)
- [渠道设置](../use-nanobot/configuration.md#channel-settings)
- [配对审批](../use-nanobot/configuration.md#pairing)
- [部署](../advanced/deployment.md)
