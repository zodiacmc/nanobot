# 连接 Slack

通过 Socket Mode 将 nanobot 连接到 Slack，首次可用设置不需要公网 Webhook URL。

## 完成后你会得到什么

- 启用了 Socket Mode 的 Slack 应用
- Bot Token 和 App-Level Token
- 已启用的 `slack` 渠道
- 完成私聊配对，并用获批用户测试提及回复

## 前置条件

- 当前 nanobot WebUI 或 CLI 已能正常回复，否则先完成[快速开始](../getting-started/quick-start.md)。
- 在 Slack 工作区中创建应用的权限。

## 继续使用当前实例

已经在 WebUI 聊天时，保持页面打开并继续；它已经启动 Gateway。以后重新打开时，使用同一安装的 `nanobot webui`，不需要再次安装。

终端或服务器环境使用下方的手动配置，沿用正常工作的可执行程序、配置和实例目录。Docker 用户使用[容器命令](../advanced/deployment.md#docker-compose)。

## 启用 Slack 渠道

创建 Slack 应用，启用 Socket Mode，取得 Bot Token 和具有 `connections:write` 权限的 App-Level Token，并配置所需的事件订阅。在 **应用 → 聊天平台 → Slack** 填入两个 Token，启用并保存渠道。需要配对时，展开 **Advanced**，将私聊策略设为 **Allowlist**，保持私聊白名单为空，再按提示重启。

私聊审批不限制群聊访问。下方的提及策略允许任何成员在 Bot 可见的频道中调用它。只需要私聊时，将群聊策略设为 **Allowlist**，并保持群聊白名单为空。允许指定频道时，添加其 ID；这些频道的所有成员均可按配置的提及与讨论串规则使用 Bot。

手动配置

安装可选渠道依赖：

```bash
nanobot plugins enable slack
```

在 Slack 创建应用，开启 Socket Mode，生成带 `connections:write` 权限的 App-Level Token，添加 Bot 权限、订阅 Bot 事件，再把应用安装到工作区。

将以下片段合并到 `~/.nanobot/config.json`：

```json
{
  "channels": {
    "slack": {
      "enabled": true,
      "botToken": "xoxb-...",
      "appToken": "xapp-...",
      "groupPolicy": "mention",
      "dm": {
        "policy": "allowlist"
      }
    }
  }
}
```

Slack 默认开放私聊。将 `dm.policy` 设为 `"allowlist"` 且不填写 `dm.allowFrom`，新私聊发送者才会收到配对码；审批后才能正常使用 Bot。

## 应用设置

在 WebUI 中按提示重启，首次测试时保持启动器运行，不必启动另一个 Gateway。之后需要无人值守运行时，使用[后台或服务模式](../use-nanobot/cli-reference.md#gateway)。

手动修改配置后，通过所属终端、后台模式的 `nanobot gateway restart`，或系统服务、容器管理器重启已有 Gateway。没有运行中的实例时，启动 `nanobot gateway` 并保持运行。诊断命令在另一个终端执行，使用同一安装和配置。

## 测试消息

直接私聊 Slack Bot，应收到配对码。回到 WebUI 配对提示，输入自己私聊中的代码。只有匹配的待处理请求会获批，不要输入别人的代码。然后再次发送消息。

仅使用终端配对

在另一个本地终端中，使用同一实例运行：

```bash
nanobot agent -m "/pairing approve ABCD-EFGH"
```

将示例代码替换为实际配对码。

再次私聊 Bot，或在频道中提及它：

```text
@nanobot Hello from Slack
```

## 安全提醒

- 除非明确需要处理所有频道消息，否则保持 `groupPolicy: "mention"`。
- 需要配对审批时，保持 `dm.policy: "allowlist"`。
- 使用白名单群聊策略和 `groupAllowFrom` 限定获批频道。
- 更改权限后重新将 Slack 应用安装到工作区。
- 不要将 Bot Token 或 App-Level Token 提交到代码仓库。

## 排查问题

- Socket Mode 失败：确认 App-Level Token 以 `xapp-` 开头。
- Bot 无法发送文件：添加 `files:write`，重新安装 Slack 应用并重启 nanobot。
- 未配对就收到正常私聊回复：检查 `dm.policy` 是否为 `"allowlist"`。
- 频道消息被忽略：检查事件订阅和群聊策略。

## 下一步

- [聊天应用参考](../getting-started/chat-apps.md)
- [配置网页搜索](configure-web-search.md)
- [长期任务](long-running-ai-agent.md)
- [部署](../advanced/deployment.md)
