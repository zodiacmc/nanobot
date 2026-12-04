# 连接 Discord

将 nanobot 连接到 Discord，让用户通过私聊或服务器频道与自托管 Agent 对话。

## 完成后你会得到什么

- Discord Bot 应用
- 已开启的 Message Content Intent
- 已启用的 `discord` 渠道
- 一次私聊或提及测试

## 前置条件

- 当前 nanobot WebUI 或 CLI 已能正常回复，否则先完成[快速开始](../getting-started/quick-start.md)。
- Discord Developer Portal 访问权限。
- 一个可以邀请 Bot 加入的 Discord 服务器。

## 继续使用当前实例

已经在 WebUI 聊天时，保持页面打开并继续；Gateway 已在运行。以后使用同一安装的 `nanobot webui` 重新打开，不需要重复安装。

终端或服务器环境使用下方手动配置，沿用正常工作的可执行程序、配置和实例目录。Docker 用户使用[容器命令](../advanced/deployment.md#docker-compose)。

## 启用 Discord 渠道

创建 Discord 应用和 Bot，打开 **Message Content Intent**，邀请时授予读取历史与发送消息的权限。在 **应用 → 聊天平台 → Discord** 填入 Token，启用并保存渠道。在 **Advanced** 设置允许的频道与回复行为，按提示重启。

手动配置

安装可选渠道依赖：

```bash
nanobot plugins enable discord
```

创建 Discord 应用，添加 Bot，复制 Token，并在 Bot 设置中启用 `MESSAGE CONTENT INTENT`。

将以下片段合并到 `~/.nanobot/config.json`：

```json
{
  "channels": {
    "discord": {
      "enabled": true,
      "token": "YOUR_BOT_TOKEN",
      "allowChannels": [],
      "groupPolicy": "mention",
      "streaming": true,
      "replyToMessage": false
    }
  }
}
```

省略 `allowFrom` 会使用配对审批。新用户先私聊 Bot 取得配对码，获批后才能在服务器中使用。

邀请 Bot 时授予读取历史与发送消息的权限。

设置 `replyToMessage: true` 可使用 Discord 原生回复界面；默认 `false` 保持原有发送方式。

## 应用设置

在 WebUI 中按提示重启，首次测试时保持启动器运行，不必启动另一个 Gateway。之后需要无人值守运行时，使用[后台或服务模式](../use-nanobot/cli-reference.md#gateway)。

手动修改配置后，通过所属终端、后台模式的 `nanobot gateway restart`，或系统服务、容器管理器重启已有 Gateway。没有运行中的实例时，启动 `nanobot gateway` 并保持运行。诊断命令在另一个终端执行，使用同一安装和配置。

## 测试消息

先私聊 Bot，应收到配对码。回到 WebUI 配对提示，输入自己私聊中的代码。只有匹配的待处理请求会获批，不要输入别人的代码，然后再发一次消息。

仅使用终端配对

在另一个本地终端中，使用同一实例运行：

```bash
nanobot agent -m "/pairing approve ABCD-EFGH"
```

将示例代码替换为实际配对码。

获批后，在允许的服务器频道中提及 Bot：

```text
@your-bot Hello from Discord
```

## 安全提醒

- 首次部署保持 `groupPolicy: "mention"`。
- 用 `allowChannels` 限定 Bot 工作的服务器频道。
- 用户访问优先使用配对，仅在需要静态白名单时添加 `allowFrom`。
- 未明确会话路由前，不要在繁忙频道中开放所有消息回复。
- 邀请 Bot 加入共享服务器前，检查工具权限。

## 排查问题

- 收不到消息：确认 Message Content Intent 已启用。
- 私聊返回配对码：先批准再测试正常回复。
- 服务器消息被忽略：检查配对是否获批、`allowChannels` 和消息是否 @ Bot。
- Bot 无法回复：检查邀请权限及频道级权限覆盖。

## 下一步

- [聊天应用参考](../getting-started/chat-apps.md)
- [配对审批](../use-nanobot/configuration.md#pairing)
- [Agent 记忆](ai-agent-memory.md)
- [配置 MCP 工具](configure-mcp-tools.md)
