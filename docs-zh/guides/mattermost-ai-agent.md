# 连接 Mattermost

本指南通过内置 Mattermost 渠道连接 nanobot，使用 WebSocket 事件和 Mattermost REST API 收发消息。

## 完成后你会得到什么

- Mattermost Bot 账户或 Token
- 已启用的 `mattermost` 渠道
- 首次部署仅在群聊被提及时回复的策略
- 一次配对后的私聊或提及测试

## 前置条件

- 当前 nanobot WebUI 或 CLI 已能正常回复，否则先完成[快速开始](../getting-started/quick-start.md)。
- Mattermost 服务器 URL。
- Bot 账户的 Bot Token 或个人访问令牌。

## 继续使用当前实例

已经在 WebUI 聊天时，保持页面打开并继续；Gateway 已在运行。以后使用同一安装的 `nanobot webui` 重新打开，不需要重复安装。

终端或服务器环境使用下方手动配置，沿用正常工作的可执行程序、配置和实例目录。Docker 用户使用[容器命令](../advanced/deployment.md#docker-compose)。

## 启用 Mattermost 渠道

准备 Bot Token 和 Team ID，在 **应用 → 聊天平台 → Mattermost** 输入服务器 URL、Token 和 Team ID。在 **Advanced** 设置群聊和讨论串策略；需要私聊配对时，选择 **Allowlist** 并清空私聊白名单。启用、保存渠道，再按提示重启。

私聊审批不限制群聊访问。下方的提及策略允许任何成员在 Bot 可见的频道中调用它。只需要私聊时，将群聊策略设为 **Allowlist**，并保持群聊白名单为空。允许指定频道时，添加其 ID；这些频道的所有成员均可按配置的提及与讨论串规则使用 Bot。

手动配置

将以下片段合并到 `~/.nanobot/config.json`：

```json
{
  "channels": {
    "mattermost": {
      "enabled": true,
      "serverUrl": "https://mattermost.example.com",
      "token": "YOUR_MATTERMOST_TOKEN",
      "teamId": "YOUR_TEAM_ID",
      "groupPolicy": "mention",
      "groupPolicyInThread": "open",
      "replyInThread": true,
      "dm": {
        "policy": "allowlist"
      }
    }
  }
}
```

`teamId` 将渠道限定到一个 Mattermost 团队。首次测试保持 `groupPolicy: "mention"`。`groupPolicyInThread` 控制讨论串中的回复，可选 `"mention"`、`"open"` 或 `"allowlist"`；省略时继承 `groupPolicy`，保持已有配置行为。希望讨论串中的追问不必再次 @ 时，显式设为 `"open"`。

当 `groupPolicy` 为 `"allowlist"`，`groupAllowFrom` 始终限制顶层帖子与讨论串的外层频道范围。讨论串策略不能开放白名单之外的频道。

Mattermost 默认开放私聊。将 `dm.policy` 设为 `"allowlist"` 且不填写 `dm.allowFrom`，新私聊发送者才会收到配对码；审批后才能正常使用。

## 应用设置

在 WebUI 中按提示重启，首次测试时保持启动器运行，不必启动另一个 Gateway。之后需要无人值守运行时，使用[后台或服务模式](../use-nanobot/cli-reference.md#gateway)。

手动修改配置后，通过所属终端、后台模式的 `nanobot gateway restart`，或系统服务、容器管理器重启已有 Gateway。没有运行中的实例时，启动 `nanobot gateway` 并保持运行。诊断命令在另一个终端执行，使用同一安装和配置。

## 测试消息

私聊 Bot 账户，应收到配对码。回到 WebUI 配对提示，输入自己私聊中的代码。只有匹配的待处理请求会获批，不要输入别人的代码，然后再发一次消息。

仅使用终端配对

在另一个本地终端中，使用同一实例运行：

```bash
nanobot agent -m "/pairing approve ABCD-EFGH"
```

将示例代码替换为实际配对码。

再次私聊，或在 Bot 可访问的频道中提及它：

```text
@nanobot Hello from Mattermost
```

## 安全提醒

- 部署服务时，通过环境变量保存 Mattermost Token。
- 需要配对审批时，保持 `dm.policy: "allowlist"`。
- 将 Bot 加入繁忙频道前，先使用仅提及回复。
- 开放更多频道前，检查文件和 Shell 工具权限。

## 排查问题

- 启动提示 `serverUrl and token must be configured`：检查驼峰形式的配置键名。
- 私聊被忽略：检查 `dm` 策略和配对审批状态。
- 频道消息被忽略：确认消息提及了 Bot，且 Bot 属于该团队和频道。
- 讨论串回复不符合预期：检查 `groupPolicyInThread`、`replyInThread` 与 `includeThreadContext`。

## 下一步

- [聊天应用参考](../getting-started/chat-apps.md)
- [配对审批](../use-nanobot/configuration.md#pairing)
- [长期任务](long-running-ai-agent.md)
- [部署](../advanced/deployment.md)
