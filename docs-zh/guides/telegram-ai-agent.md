# 连接 Telegram

把 Telegram Bot 连接到 nanobot 后，发送给它的消息会使用当前实例的模型、工具、记忆和工作区。

## 完成后你会得到什么

- 通过 BotFather 创建的 Telegram Bot
- 已启用的 `telegram` 渠道
- 正在运行的 Gateway
- 一个经过配对审批的 Telegram 账户

## 前置条件

- 当前 nanobot WebUI 或 CLI 已能正常回复，否则先完成[快速开始](../getting-started/quick-start.md)。
- 一个 Telegram 账户。
- Bot Token：在 Telegram 找到 `@BotFather`，发送 `/newbot`，按提示设置名称与用户名，再复制返回的 Token。不要公开它。

## 继续使用当前实例

已经在 WebUI 聊天时，保持页面打开并继续；它已经启动 Gateway。以后重新打开时，使用同一安装的 `nanobot webui`，不需要再次安装 nanobot。

终端或服务器环境使用下方的手动配置，沿用已经能正常工作的可执行程序、配置和实例目录。Docker 用户使用[容器命令](../advanced/deployment.md#docker-compose)。

## 在 WebUI 中连接 Telegram

打开 **应用 → 聊天平台 → Telegram**：

1. 尚未安装 Telegram 支持时，打开开关并确认安装。
2. 粘贴 BotFather 提供的 Token。
3. Gateway 无法直接访问 Telegram 时，在 **Settings → Advanced → Shared proxy** 设置代理地址，例如 `http://127.0.0.1:7890`，再打开 Telegram 高级选项中的 **Use proxy**。
4. 保存并启用 Telegram。首次私人使用时，将发送者白名单留空，要求新用户先配对；不要设为 `*`。

保存 Bot Token 后就会出现配置徽标。连接检查是独立步骤：Telegram 暂时不可达不表示已保存配置失效，只要 Gateway 的运行环境能访问网络，Bot 就可以继续使用。

已保存的 Token 和代理 URL 会被遮蔽。**Use proxy** 同时将共享代理应用于连接检查与正常 Telegram 流量。

## 手动设置

手动配置

无界面安装先启用 Telegram 支持：

```bash
nanobot plugins enable telegram
```

将以下片段合并到 `~/.nanobot/config.json`：

```json
{
  "network": { "proxy": "http://127.0.0.1:7890" },
  "channels": {
    "telegram": {
      "enabled": true,
      "token": "YOUR_BOT_TOKEN",
      "useProxy": true
    }
  }
}
```

Gateway 能直接访问 Telegram 时，不要开启 `useProxy`。

省略 `allowFrom` 会使用配对审批。新用户首次私聊只会收到配对码，不会直接获得 Agent 访问权。

Telegram 默认使用长轮询。公网 HTTPS 部署也可配置 Webhook，但首次测试建议先使用长轮询。

## 应用设置

在 WebUI 中按提示重启，首次测试时保持启动器运行，不必启动另一个 Gateway。之后需要无人值守运行时，使用[后台或服务模式](../use-nanobot/cli-reference.md#gateway)。

手动修改配置后，通过所属终端、后台模式的 `nanobot gateway restart`，或系统服务、容器管理器重启已有 Gateway。没有运行中的实例时，启动 `nanobot gateway` 并保持运行。诊断命令在另一个终端执行，使用同一安装和配置。

## 测试消息

在 Telegram 私聊 Bot，发送：

```text
Hello from Telegram
```

Bot 应返回配对码。回到 WebUI 配对提示，输入自己 Telegram 私聊中的配对码。不要批准别人的代码；未经批准的发送者只会收到配对码，而不是 Agent 回复。

仅使用终端配对

在另一个本地终端中，使用同一实例运行：

```bash
nanobot agent -m "/pairing approve ABCD-EFGH"
```

将示例代码替换为实际配对码。

审批后再发一次消息，确认私聊收到正常 Agent 回复。

## 安全提醒

- 首次设置优先使用配对。只有明确需要静态白名单时才添加 `allowFrom`。
- 除非 Bot 已隔离或明确需要公开，否则不要使用 `allowFrom: ["*"]`。
- Token 泄露到日志或共享文件后，立即通过 BotFather 轮换。
- 添加群聊或更多用户前，检查工具访问权限。

## 排查问题

- 渠道未出现：在同一 Python 环境中重新运行 `nanobot plugins enable telegram`。
- 已保存配置但连接检查失败：Token 仍然保留。确认 Gateway 能访问 `api.telegram.org`，或配置 **Shared proxy** 并开启 Telegram 的 **Use proxy**。
- Telegram 拒绝 Token：从 BotFather 复制当前 Token，或重新生成。
- 收不到消息：检查 **应用 → 聊天平台** 中的运行状态和当前 Gateway 日志，确认渠道启用且网络可达；不要通过启动第二个 Gateway 来诊断第一个。
- 首次私聊收到配对码：这是预期行为，先批准再测试正常回复。
- Telegram Web 显示不支持的富消息：保持 `richMessages` 关闭。

如果保存设置后渠道认证失败，请从渠道平台重新获取并填写正确的令牌或密钥。升级会修复已知的浏览器自动填充问题，但不会恢复已被覆盖的值。不打算更换的密钥字段留空即可保留原值。

## 下一步

- [聊天应用参考](../getting-started/chat-apps.md)
- [Agent 记忆](ai-agent-memory.md)
- [长期任务](long-running-ai-agent.md)
- [配置 MCP 工具](configure-mcp-tools.md)
