# 连接飞书与 Lark

通过 `feishu` 渠道连接飞书或 Lark。渠道使用 WebSocket 长连接，首次设置不需要公网 Webhook URL。

## 完成后你会得到什么

- 连接到 nanobot 的飞书或 Lark Bot 应用
- `config.json` 中已启用的 `feishu` 渠道
- 一个经过配对审批的用户
- 首次部署仅在群聊被提及时回复的策略

## 前置条件

- 当前 nanobot WebUI 或 CLI 已能正常回复，否则先完成[快速开始](../getting-started/quick-start.md)。
- 可以创建或审批 Bot 应用的飞书或 Lark 账户。
- 能够持续运行 `nanobot gateway` 的环境。

## 继续使用当前实例

已经在 WebUI 聊天时，保持页面打开并继续；Gateway 已在运行。以后使用同一安装的 `nanobot webui` 重新打开，不需要重复安装。

终端或服务器环境使用下方手动配置，沿用正常工作的可执行程序、配置和实例目录。Docker 用户使用[容器命令](../advanced/deployment.md#docker-compose)。

## 启用飞书渠道

打开 **应用 → 聊天平台 → Feishu**，按照二维码连接流程操作。如有提示，先安装渠道支持，再打开授权链接或扫码。使用已有应用时，在设置面板输入 App ID 和 App Secret。启用、保存渠道，并按提示重启。

手动配置

安装可选渠道依赖：

```bash
nanobot plugins enable feishu
```

最简单的方式是二维码登录：

```bash
nanobot channels login feishu
```

打开输出的 URL 或扫描二维码。nanobot 会将生成的 `appId`、`appSecret`、`domain` 和 `enabled` 写入当前配置。

在 WebUI 的 **应用 → 聊天平台 → Feishu** 中，第一个 Bot 使用 **Connect**；已有助手下方可选择 **Add another assistant**。每个新助手都有独立设置和发送者审批，添加助手不会替换已有 Bot。取消二维码流程可以停止尚未完成的授权。

无法扫码时，手动创建飞书或 Lark 应用，将以下片段合并到 `~/.nanobot/config.json`：

```json
{
  "channels": {
    "feishu": {
      "enabled": true,
      "appId": "cli_xxx",
      "appSecret": "xxx",
      "groupPolicy": "mention",
      "streaming": true,
      "domain": "feishu"
    }
  }
}
```

省略 `allowFrom` 会使用配对审批。新用户应先私聊 Bot，取得配对码并获批，再正常使用。

手动创建的应用需要启用 Bot 能力、接收消息事件和长连接模式。如果无法取得 `cardkit:card:write` 权限，设置 `"streaming": false`。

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

获批后，再次私聊 Bot，或在群聊中提及它：

```text
@nanobot Hello from Feishu
```

## 安全提醒

- 首次设置优先使用配对，仅在需要静态白名单时添加 `allowFrom`。
- 邀请 Bot 加入繁忙群聊前，保持 `groupPolicy: "mention"`。
- 部署服务时，通过环境变量保存应用密钥。
- 添加更多用户前，检查文件、Shell 和网页工具权限。

## 排查问题

- 无法二维码登录：使用完整聊天应用参考中的手动应用设置。
- 流式卡片失败：确认 `cardkit:card:write` 权限，或设置 `"streaming": false`。
- 收不到消息：检查事件权限、长连接模式与 `nanobot gateway --verbose` 日志。
- 首次私聊返回配对码：先批准再测试正常回复。
- WebUI 无法批准待处理代码：检查错误并选择 **Retry**。代码仍有效时，不必重新申请。
- WebUI 提示配对码发送失败：私聊已经到达 nanobot，但回复未送达。检查 Gateway 日志中的飞书错误和请求 ID，确认应用拥有 `im:message:send_as_bot` 权限，并发布权限变更。再次私聊可重试，未过期的代码会被复用。配对回复是纯文本，不需要流式卡片权限。
- 既没有代码也没有配对请求：检查运行中的 Gateway、接收消息订阅，以及私聊的是哪个助手。保存 App ID 和 App Secret 只代表 **Configured**，不代表消息投递已经验证。不要把 `allowFrom` 设为 `*` 来绕过配对问题。

## 下一步

- [聊天应用参考](../getting-started/chat-apps.md)
- [配对审批](../use-nanobot/configuration.md#pairing)
- [Agent 记忆](ai-agent-memory.md)
- [配置 MCP 工具](configure-mcp-tools.md)
