# 聊天应用

nanobot 可以连接 Telegram、Discord、Slack、微信、Email、Mattermost、Linear 等平台。本页是完整的渠道参考。如果只想尽快接通某一个平台，建议先从对应教程开始：

| 平台 | 跟随这份教程 |
| --- | --- |
| Telegram | [用 nanobot 搭建 Telegram AI Agent](../guides/telegram-ai-agent.md) |
| Discord | [用 nanobot 搭建 Discord AI Agent](../guides/discord-ai-agent.md) |
| Slack | [用 nanobot 搭建 Slack AI Agent](../guides/slack-ai-agent.md) |
| 飞书 | [用 nanobot 搭建飞书 AI Agent](../guides/feishu-ai-agent.md) |
| WhatsApp | [用 nanobot 搭建 WhatsApp AI Agent](../guides/whatsapp-ai-agent.md) |
| WhatsApp Agent Platform | [连接 WhatsApp Agent Platform](../guides/whatsapp-agent-platform.md) |
| 微信 | [用 nanobot 搭建微信 AI Agent](../guides/wechat-ai-agent.md) |
| QQ | [用 nanobot 搭建 QQ AI Agent](../guides/qq-ai-agent.md) |
| Email | [用 nanobot 搭建 Email AI Agent](../guides/email-ai-agent.md) |
| Mattermost | [用 nanobot 搭建 Mattermost AI Agent](../guides/mattermost-ai-agent.md) |
| Linear | [将 nanobot 作为原生 Linear Agent 使用](../guides/linear-agent.md) |

想接入自己的平台？请查看[聊天渠道包指南](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/docs/channel-package-guide.md)。

配置聊天应用前，先确认本地 CLI 可以正常回复：

```bash
nanobot agent -m "Hello!"
```

如果失败，请先通过[快速开始](quick-start.md)、[Provider 与模型](../use-nanobot/providers-and-models.md)和[故障排查](../advanced/troubleshooting.md)修好安装、配置、Provider 或模型。渠道配置完成后，聊天应用仍需要 `nanobot gateway` 持续运行。

## 推荐：在 WebUI 中设置

普通本机环境可以让 WebUI 写入并校验渠道配置：

1. 运行 `nanobot webui`。
2. 打开侧栏的 **Channels（渠道）**。
3. 搜索目标平台，打开它的设置面板。
4. 按面板提示填写凭据或完成二维码登录。界面会告诉你平台端需要准备哪些 Token、权限、账户或 URL。
5. 出现提示时，让 nanobot 安装该渠道的可选支持包。
6. 如果 WebUI 提示需要重启，请从界面重启。
7. 发送一条私聊测试消息。如果渠道返回配对码，请在 WebUI 中批准待处理请求，然后再发一次。

nanobot 0.4.2 的 **应用 → 聊天平台** 位于侧栏。无界面或由部署系统管理的实例可使用下方的[手动设置方法](#manual-setup-pattern)。如果运行的是旧版本，请先从版本菜单切换到对应文档，再修改配置。

如果保存设置后渠道认证失败，请从渠道平台重新获取并填写正确的令牌或密钥。升级会修复已知的浏览器自动填充问题，但不会恢复已被覆盖的值。不打算更换的密钥字段留空即可保留原值。

默认只有同一台机器上的 WebUI 可以安装可选软件包。除非管理员明确开启此能力，否则远程浏览器客户端不能修改 Python 环境。引导式安装不可用时，请在本机运行 `nanobot plugins enable <channel>`。

下面会说明各聊天平台需要准备什么，并为直接管理 `config.json` 的部署提供手动配置。

> [!NOTE]
> 如果你从“默认安装聊天应用 SDK”的旧版本升级，请在运行 nanobot 的同一个 Python 环境中启用渠道，让 nanobot 安装其 Manifest 声明的依赖：
>
> ```bash
> nanobot plugins enable <channel>
> ```
>
> 请把 `<channel>` 换成 `telegram`、`slack`、`feishu`、`dingtalk`、`matrix`、`qq`、`napcat`、`weixin`、`wecom`、`msteams` 或 `whatsapp_agent` 等名称。之后要关闭渠道，可以运行 `nanobot plugins disable <channel>`。nanobot 会保留已保存的设置，但下次重启后不再加载该渠道。

## 手动设置方法

手动配置

下面的大多数示例都是需要合并进 `~/.nanobot/config.json` 的片段。示例包含 `allowFrom` 时，表示使用静态白名单。使用通用发送者白名单的渠道可以省略 `allowFrom`，改为配对审批。Slack 和 Mattermost 则需要设置 `dm.policy: "allowlist"` 并清空 `dm.allowFrom`，才会对私聊使用配对；群聊策略独立于私聊审批。

所有聊天应用都遵循同一套流程：

1. 在聊天平台中创建或准备 Bot/账户。
2. 复制平台提供的 Token、Secret、二维码登录状态、Webhook URL 或账户 ID。
3. 把该平台的 JSON 片段合并进 `~/.nanobot/config.json`。
4. 使用私聊配对时，按上述渠道策略设置，让第一次私聊收到配对码，再运行 `/pairing approve <code>` 批准。
5. Email 等不支持配对的渠道，应通过 `allowFrom` 或平台专用 Allowlist 严格限制访问范围。
6. 检查 nanobot 是否识别了刚才配置的渠道：

```bash
nanobot channels status
```

7. 启动 Gateway，并让这个终端保持运行：

```bash
nanobot gateway
```

8. 发送一条私聊测试消息。如果 Bot 返回配对码，请批准后再发一次。群聊需要遵循对应渠道的 `groupPolicy`：许多渠道默认只在被提及时回复，Matrix 和 WhatsApp 则默认开放群聊回复。

如果 `nanobot channels status` 没有显示渠道已启用，通常是配置片段位置不对、渠道名称拼错，或者你编辑的不是 nanobot 实际读取的配置文件。如果渠道已启用却收不到消息，请运行 `nanobot gateway --verbose`，对照平台端凭据、事件权限和 Allowlist。

> `allowFrom: ["*"]` 会绕过配对，让所有能接触到该渠道的人都可以与 Bot 对话。只有明确需要这样开放，或者在私有沙盒中临时测试时才应使用。

| 渠道 | 需要准备什么 |
| --- | --- |
| **Telegram** | 从 @BotFather 获取的 Bot Token |
| **Discord** | Bot Token + Message Content Intent |
| **WhatsApp** | 扫描二维码（`nanobot channels login whatsapp`） |
| **WhatsApp Agent Platform** | WhatsApp → Settings → Agents 中的 Agent API Token |
| **微信（Weixin）** | 扫描二维码（`nanobot channels login weixin`） |
| **飞书** | 扫描二维码（`nanobot channels login feishu`），或 App ID + App Secret |
| **钉钉** | App Key + App Secret |
| **Slack** | Bot Token + App-Level Token |
| **Matrix** | Homeserver URL + Access Token |
| **Email** | IMAP/SMTP 凭据 |
| **QQ** | 扫描二维码（`nanobot channels login qq`），或 App ID + App Secret |
| **Napcat（QQ）** | Napcat 正向 WebSocket URL + Access Token |
| **企业微信** | Bot ID + Bot Secret |
| **Microsoft Teams** | App ID + App Password + 公网 HTTPS Endpoint |
| **Mochat** | Claw Token，可自动设置 |
| **Signal** | signal-cli Daemon + 手机号码 |
| **Linear** | 私有 OAuth 应用，以及公网 HTTPS 回调和 Webhook URL |

**Linear**

Linear 是原生 Agent 渠道，不是评论机器人。用户需要在 Issue 中明确 @ 已安装的 nanobot 应用来启动任务。同一 Agent Session 中的后续指令会延续原来的 nanobot 会话，不必再次 @；普通 Issue 评论不会触发 nanobot。

原生 Agent API 通过 Webhook 接收事件，因此 Linear 必须能够访问一个公网 HTTPS URL。不具备公网 IP 时，可以用 HTTPS 隧道将请求转发到 nanobot 本地监听端口；公网服务器则可使用反向代理。长期使用建议配置固定域名。临时隧道适合测试，但域名变化后，必须同步修改 nanobot 的公网 URL 和应用的回调、Webhook URL。

推荐从 **应用 → 聊天平台 → Linear** 开始。输入公网 URL 并等待自动保存，选择 **Create prefilled Linear app** 创建应用，再把 Client ID、Client Secret 和 Webhook Signing Secret 复制回来。离开各个密钥输入框即可保存；保存完成后选择 **Connect Linear**。OAuth 只请求 `read`、`write` 和 `app:mentionable`，不请求 `app:assignable`，因此新任务必须由 @ 提及启动。

完整设置、隧道示例、权限边界和排障方法见[原生 Linear Agent 指南](../guides/linear-agent.md)。

**Telegram**

**推荐：通过 WebUI 设置**

1. 使用 `@BotFather` 创建 Bot，并复制 Token。
2. 运行 `nanobot webui`，打开 **应用 → 聊天平台 → Telegram**。
3. 粘贴 Token。如果 Gateway 无法直接访问 Telegram，在 **Settings → Advanced → Shared proxy** 设置代理地址，再打开 Telegram 高级选项中的 **Use proxy**。
4. 保存并启用 Telegram，然后向 Bot 发送一条私聊消息。

配置徽标表示 nanobot 找到了已保存的 Token；实时连接检查是独立的，因此 Telegram 或 Proxy 临时不可用时，不会让现有配置消失。保存的 Token 和 Proxy URL 会保持遮蔽。

配对和排障步骤见 [Telegram 分步指南](../guides/telegram-ai-agent.md)。

**手动设置**

安装可选渠道依赖：

```bash
nanobot plugins enable telegram
```

**1. 创建 Bot**

- 打开 Telegram，搜索 `@BotFather`；
- 发送 `/newbot`，按提示完成；
- 复制生成的 Token。

**2. 配置**

```json
{
  "channels": {
    "telegram": {
      "enabled": true,
      "token": "YOUR_BOT_TOKEN",
      "allowFrom": ["YOUR_USER_ID"]
    }
  }
}
```

如果 Gateway 无法直接访问 Telegram，请先设置共享代理地址，再为 Telegram 启用代理：

```json
{
  "network": { "proxy": "http://127.0.0.1:7890" },
  "channels": {
    "telegram": {
      "useProxy": true
    }
  }
}
```

支持 HTTP、HTTPS、SOCKS5 和 SOCKS5H Proxy URL。包含用户名或密码的 Proxy URL 应按 Secret 处理。

> 推荐通过配对审批确认发送者，不必手动复制 ID。需要静态白名单时，使用配对请求中记录的数字 Telegram 用户 ID。`@username` 是用户名，不是数字 ID；nanobot 为兼容旧配置也接受不带 `@` 的用户名，但用户名可以更改。
>
> `richMessages` 默认为 `false`。只有 Telegram 客户端支持 Bot API 10.1 Rich Message，而且你确实希望获得更丰富的 Markdown 渲染时，才应设为 `true`。Telegram Web 可能把 Rich Message 显示成“不支持的消息”，因此请保持关闭。

**3. 运行**

```bash
nanobot gateway
```

**Webhook 模式（可选）**

Telegram 默认使用 Long Polling。要通过 Webhook 接收更新，请准备一个公网 HTTPS URL，把请求转发到 nanobot 的本地 Listener，并将 `mode` 设为 `webhook`：

```json
{
  "channels": {
    "telegram": {
      "enabled": true,
      "token": "YOUR_BOT_TOKEN",
      "mode": "webhook",
      "webhookUrl": "https://example.com/telegram",
      "webhookListenHost": "127.0.0.1",
      "webhookListenPort": 8081,
      "webhookPath": "/telegram",
      "webhookSecretToken": "CHANGE_ME_RANDOM_SECRET",
      "webhookMaxConnections": 4,
      "allowFrom": ["YOUR_USER_ID"]
    }
  }
}
```

> Webhook 模式必须设置 `webhookSecretToken`。不要在没有反向代理或 Tunnel 的情况下，直接把本地 Webhook Listener 暴露到公网。TLS 和 Host Policy 由代理处理；nanobot 只在 `webhookListenHost:webhookListenPort` 上监听，并验证 Telegram Webhook Secret Token。`webhookMaxConnections` 默认为 `4`；在把更新送给 Agent 前，nanobot 仍会按对话串行处理 Telegram 更新。
>
> `webhookUrl` 是注册给 Telegram 的公网 HTTPS URL，`webhookPath` 是 nanobot 本地监听路径。两者通常使用相同路径，但反向代理或 Tunnel 改写请求路径时也可以不同。

**Mochat（Claw IM）**

默认使用 **Socket.IO WebSocket**，失败时回退到 HTTP Polling。

**安装可选实时通信依赖**

```bash
nanobot plugins enable mochat
```

即使没有这些依赖，Mochat 仍可以通过 HTTP Polling 工作。

**1. 让 nanobot 帮你设置 Mochat**

直接把下面的消息发送给 nanobot，并将 `xxx@xxx` 换成真实邮箱：

```text
阅读 https://raw.githubusercontent.com/HKUDS/MoChat/refs/heads/main/skills/nanobot/skill.md 并注册 Mochat。我的邮箱是 xxx@xxx，请将我绑定为你的所有者，并在 Mochat 上私信我。
```

nanobot 会自动注册、更新 `~/.nanobot/config.json`，然后连接 Mochat。

**2. 重启 Gateway**

```bash
nanobot gateway
```

到这里就完成了，后续步骤由 nanobot 处理。

  
手动配置（高级）

如果想自己配置，请把下面内容加入 `~/.nanobot/config.json`：

> 请妥善保管 `claw_token`。它只能通过 `X-Claw-Token` Header 发送到你的 Mochat API Endpoint。

```json
{
  "channels": {
    "mochat": {
      "enabled": true,
      "base_url": "https://mochat.io",
      "socket_url": "https://mochat.io",
      "socket_path": "/socket.io",
      "claw_token": "claw_xxx",
      "agent_user_id": "6982abcdef",
      "sessions": ["*"],
      "panels": ["*"],
      "reply_delay_mode": "non-mention",
      "reply_delay_ms": 120000
    }
  }
}
```

**Discord**

**1. 创建 Bot**

- 打开 [https://discord.com/developers/applications；](https://discord.com/developers/applications%EF%BC%9B)
- 创建 Application → Bot → Add Bot；
- 复制 Bot Token。

**2. 启用 Intent**

- 在 Bot 设置中启用 **MESSAGE CONTENT INTENT**；
- 如果计划根据成员信息设置 Allowlist，可以再启用 **SERVER MEMBERS INTENT**。

**3. 获取 User ID**

- Discord Settings → Advanced → 启用 **Developer Mode**；
- 右键单击自己的头像 → **Copy User ID**。

**4. 配置**

```json
{
  "channels": {
    "discord": {
      "enabled": true,
      "token": "YOUR_BOT_TOKEN",
      "allowFrom": ["YOUR_USER_ID"],
      "allowChannels": [],
      "groupPolicy": "mention",
      "streaming": true,
      "replyToMessage": false
    }
  }
}
```

> `groupPolicy` 决定 Bot 在群组渠道中何时回复：
>
> - `"mention"`（默认）— 只有被 @ 提及时回复；
> - `"open"` — 回复所有消息。
> - 私聊发送者必须在 `allowFrom` 中，或已有获批的配对记录。
>
> 如果把群聊策略设为 `open`，请创建私有讨论串，再 @ Bot 启动会话，否则讨论串和创建它的频道中都会启动会话。`allowChannels` 可以把 Bot 限制在指定 Discord 频道 ID 中；默认空列表允许 Bot 可见的所有频道，例如 `["1234567890", "0987654321"]`。它与 `allowFrom` 同时生效，两项都必须通过。允许父频道后，其下的讨论串也会被允许；对于论坛频道，允许父论坛就会允许其中所有帖子和讨论串。`streaming` 默认为 `true`，只在需要非流式回复时关闭。`replyToMessage` 默认为 `false`，启用后会使用 Discord 原生回复界面。

**5. 邀请 Bot**

- 打开 OAuth2 → URL Generator；
- Scopes 选择 `bot`；
- Bot Permissions 选择 `Send Messages` 和 `Read Message History`；
- 打开生成的邀请 URL，把 Bot 加入 Server。

**6. 运行**

```bash
nanobot gateway
```

**Matrix（Element）**

先启用 Matrix 支持：

```bash
nanobot plugins enable matrix
```

> [!NOTE]
> Windows 上默认关闭 Matrix 加密，因为 `matrix-nio[e2e]` 依赖 `python-olm`，而它没有预编译的 Windows Wheel。需要 Matrix E2EE 时，请使用 macOS、Linux 或 WSL2。

**1. 创建或选择 Matrix 账户**

- 在你的 Homeserver 上创建或复用 Matrix 账户，例如 `matrix.org`；
- 确认可以通过 Element 登录。

**2. 获取凭据**

- 需要准备：
  - `userId`，例如 `@nanobot:matrix.org`；
  - `password`。

由于兼容原因，`accessToken` 和 `deviceId` 仍然受支持，但为了获得可靠加密，建议使用密码登录。提供 `password` 后，`accessToken` 和 `deviceId` 会被忽略。

**3. 配置**

```json
{
  "channels": {
    "matrix": {
      "enabled": true,
      "homeserver": "https://matrix.org",
      "userId": "@nanobot:matrix.org",
      "password": "mypasswordhere",
      "e2eeEnabled": true,
      "sasVerification": true,
      "allowFrom": ["@your_user:matrix.org"],
      "groupPolicy": "open",
      "groupAllowFrom": [],
      "allowRoomMentions": false,
      "maxMediaBytes": 20971520
    }
  }
}
```

> 请持久保存 `matrix-store`；如果重启前后存储发生变化，加密 Session 状态会丢失。

| 配置项 | 作用 |
| --- | --- |
| `allowFrom` | 允许交互的用户 ID。空列表不授予静态访问权限，但之前获批的配对记录仍然有效。只有明确希望向所有人开放时才使用 `["*"]`。 |
| `groupPolicy` | `open`（默认）、`mention`、`allowlist` 或 `listen`。 |
| `groupAllowFrom` | Room Allowlist，在 Policy 为 `allowlist` 时使用。 |
| `groupPolicyOverrides` | 按 Matrix room ID 覆盖 `groupPolicy`，未列出的房间沿用全局策略。支持 `open`、`mention`、`allowlist`、`listen`；`allowlist` 仍检查 `groupAllowFrom`。 |
| `replyToMessage` | 非线程回复是否引用原消息，默认 `true`；`false` 关闭引用，不改变线程回复。 |
| `allowRoomMentions` | 在 Mention 模式下接受 `@room` 提及。 |
| `e2eeEnabled` | E2EE 支持，默认为 `true`；只使用明文时设为 `false`。 |
| `sasVerification` | 完成允许用户从 Element 发起的 SAS 设备验证，默认为 `false`。这不会添加交叉签名、消除 Element 的交叉签名信任警告，也不能让 Bot 主动发起验证。 |
| `maxMediaBytes` | 附件最大大小，默认 `20MB`；设为 `0` 会阻止所有媒体。 |

`listen` 暂存房间内已授权发送者的消息，仅在被提及时回复，规则与 `mention` 相同，也受 `allowRoomMentions` 控制。下一次触发回复会带上缓存讨论，使用后清空。有界缓存只在内存中，重启后为空且不会提示缺口。较早消息被淘汰时，上下文会注明丢弃数量。未提及机器人的消息不会收到回复。

**4. 运行**

```bash
nanobot gateway
```

**WhatsApp**

需要先安装 WhatsApp 可选依赖：

```bash
nanobot plugins enable whatsapp
```

**1. 扫描二维码关联设备**

```bash
nanobot channels login whatsapp
# Scan QR with WhatsApp → Settings → Linked Devices
```

**2. 配置**

```json
{
  "channels": {
    "whatsapp": {
      "enabled": true,
      "allowFrom": ["1234567890"]
    }
  }
}
```

在群聊中，`allowFrom` 可以包含参与者 Sender ID/LID，也可以包含群 JID 或裸群 ID。参与者条目允许该发送者在 Bot 可见的任何地方对话；群条目允许 Bot 在该群回复。

还可以指定 Session 数据库路径：

```json
{
  "channels": {
    "whatsapp": {
      "databasePath": "~/.nanobot/whatsapp-auth/neonize.db"
    }
  }
}
```

**从旧 Bridge 迁移**

- 删除 `bridgeUrl` 和 `bridgeToken`；WhatsApp 已不再运行本地 Node.js Bridge；
- 重新运行 `nanobot channels login whatsapp`；neonize 不会复用旧 Baileys Bridge 的身份验证数据；
- 将 `allowFrom` 改为 WhatsApp Sender ID，并去掉开头的 `+`。

**3. 运行**

```bash
nanobot gateway
```

**可选：静态 LID 映射**

新版 WhatsApp 有时会传入发送者 LID，而不是电话号码。当两个标识同时出现时，nanobot 会在运行中学习 LID 到号码的映射。你也可以预先写入映射，让第一条消息就能解析出号码：

```json
{
  "channels": {
    "whatsapp": {
      "enabled": true,
      "allowFrom": ["1234567890"],
      "lidMappings": { "123456789012345": "1234567890" }
    }
  }
}
```

**WhatsApp Agent Platform**

通过 WhatsApp **官方 Agent Platform API** 连接 nanobot。Agent 在 WhatsApp 中拥有独立聊天，只能与你这个创建者对话。不需要扫码配对关联设备，也没有额外的 Python 依赖。

它与 `whatsapp` 渠道不同。nanobot 是独立的第三方项目，不是 WhatsApp 产品。完整对比与操作步骤见 [WhatsApp Agent Platform 指南](../guides/whatsapp-agent-platform.md)。

**1. 在 WhatsApp 中创建 Agent**

打开 WhatsApp → **Settings → Agents → Create an agent**，然后进入 Agent 聊天 → **Chat info → API key**，复制密钥。该功能仅在部分国家开放，你的账户可能暂时没有入口。

**2. 配置**

```json
{
  "channels": {
    "whatsapp_agent": {
      "enabled": true,
      "token": "${WA_AGENT_TOKEN}"
    }
  }
}
```

`allowFrom` 可不填。平台本身已将聊天限制为 Agent 创建者；将 `allowFrom` 留空后，nanobot 会要求配对审批，而不是使用静态白名单。

**3. 运行**

```bash
nanobot gateway
```

**注意事项**

- 一个 Agent Token 同时只能由一个 Gateway 轮询；第二个会收到 `409`，日志会标记为重复轮询错误。
- Agent 对话不是端到端加密的。nanobot 和你配置的模型提供商会处理这些消息，但不会影响其他 WhatsApp 聊天。连接前请阅读[第三方 Agent 条款](https://www.whatsapp.com/legal/third-party-agents-terms)。
- 回复按 4096 字符拆分。进度与工具提示默认关闭，因为每次发送都占用同一个每分钟 12 条的额度。
- HTTP `500`、读取超时等无法确定是否发送成功的情况默认不重试，以避免重复消息。确实需要重试时，可设置 `retryAmbiguousSends: true`。

**飞书**

飞书使用 **WebSocket** 长连接，不需要公网 IP。

**快速设置：二维码登录**

```bash
nanobot plugins enable feishu
nanobot channels login feishu
# Use --force to create/sign in with a new bot
```

打开终端打印的 URL，或者用手机上的飞书/Lark 扫描二维码。安装了可选 `qrcode` 包时，nanobot 会直接在终端显示二维码；否则会打印登录 URL。nanobot 会把 `appId`、`appSecret`、`domain` 和 `enabled` 写到活动配置文件的 `channels.feishu` 下。要更新非默认配置，请加上 `--config <path>`。

如果当前账户无法使用二维码登录，请继续手动设置。

**手动设置**

**1. 创建飞书 Bot**

- 打开[飞书开放平台](https://open.feishu.cn/app)；
- 创建应用 → 启用**机器人**能力；
- **权限**：
  - 添加 `im:message`（发送消息）和 `im:message.p2p_msg:readonly`（接收消息）；
  - **流式回复**（nanobot 默认）：添加 **`cardkit:card:write`**，在飞书开发者后台中通常显示为**创建与更新卡片**。CardKit Entity 和流式 Assistant 文本都需要它。旧应用可能尚未拥有该权限，请打开**权限管理**启用，并在后台要求时**发布**新的应用版本；
  - 如果**无法**添加 `cardkit:card:write`，请在 `channels.feishu` 下设置 `"streaming": false`。Bot 仍可工作，只是会使用普通交互卡片，不再逐 Token 输出；
- **事件**：添加 `im.message.receive_v1`（接收消息）；
  - 选择**长连接**模式。设置时需要先运行 nanobot 建立连接；
- 在“凭证与基础信息”中获取 **App ID** 和 **App Secret**；
- 发布应用。

**2. 配置**

```json
{
  "channels": {
    "feishu": {
      "enabled": true,
      "appId": "cli_xxx",
      "appSecret": "xxx",
      "encryptKey": "",
      "verificationToken": "",
      "allowFrom": ["ou_YOUR_OPEN_ID"],
      "groupPolicy": "mention",
      "reactEmoji": "OnIt",
      "doneEmoji": "DONE",
      "toolHintPrefix": "🔧",
      "streaming": true,
      "domain": "feishu"
    }
  }
}
```

> `streaming` 默认为 `true`。应用没有 **`cardkit:card:write`** 权限时请设为 `false`。
> 长连接模式下，`encryptKey` 和 `verificationToken` 可不填。
> `allowFrom`：填入自己的 open\_id，向 Bot 发消息后可在 nanobot 日志中找到；使用 `["*"]` 允许所有用户。
> `groupPolicy`：`"mention"`（默认，仅在被 @ 提及时回复）或 `"open"`（回复所有群聊消息）。私聊不需要 @ 提及，但仍须通过发送者授权或配对审批。
> `reactEmoji`：表示“处理中”的 Emoji，默认为 `OnIt`。可选值见[飞书 Emoji 列表](https://open.larkoffice.com/document/server-docs/im-v1/message-reaction/emojis-introduce)。
> `doneEmoji`：可选的“已完成” Emoji，例如 `DONE`、`OK`、`HEART`。设置后，Bot 会移除 `reactEmoji`，再添加这个 Reaction。
> `toolHintPrefix`：流式卡片中内联工具提示的前缀，默认为 `🔧`。
> `domain`：中国区飞书（open.feishu.cn）使用 `"feishu"`（默认），国际版 Lark（open.larksuite.com）使用 `"lark"`。

**3. 运行**

```bash
nanobot gateway
```

> [!TIP]
> 飞书通过 WebSocket 接收消息，不需要 Webhook 或公网 IP。

**QQ（QQ 单聊）**

QQ 渠道通过 **botpy SDK** 使用 WebSocket，不需要公网 IP。目前只支持**私聊消息**。

**安装可选渠道依赖**

```bash
nanobot plugins enable qq
```

**1. 注册并创建 Bot**

- 打开 [QQ 开放平台](https://q.qq.com)，注册个人或企业开发者；
- 创建机器人应用；
- 进入**开发设置**，复制 **AppID** 和 **AppSecret**。

**2. 设置沙箱测试**

- 在机器人管理后台找到**沙箱配置**；
- 在**在消息列表配置**下单击**添加成员**，添加自己的 QQ 号；
- 添加后，用手机 QQ 扫描 Bot 二维码 → 打开 Bot 资料页 → 点击“发消息”开始聊天。

**3. 配置**

运行二维码登录并用手机 QQ 扫码，即可自动保存 AppID 和 AppSecret。再次扫码会替换 App Secret，旧密钥将失效：

```bash
nanobot channels login qq
```

也可以从 QQ 后台的**开发设置**复制 **AppID** 和 **AppSecret**，手动填入 `channels.qq`：

> - `allowFrom`：填入自己的 openid，向 Bot 发消息后可在 nanobot 日志中找到；使用 `["*"]` 允许公开访问。
> - `msgFormat`：可选。`"plain"`（默认）最兼容旧 QQ 客户端，`"markdown"` 可以在新版客户端获得更丰富的格式。
> - 准备投入生产时，请在机器人后台提交审核并发布。完整流程请查看 [QQ 机器人文档](https://bot.q.qq.com/wiki/)。

```json
{
  "channels": {
    "qq": {
      "enabled": true,
      "appId": "YOUR_APP_ID",
      "secret": "YOUR_APP_SECRET",
      "allowFrom": ["YOUR_OPENID"],
      "msgFormat": "plain"
    }
  }
}
```

**4. 运行**

```bash
nanobot gateway
```

现在从 QQ 向 Bot 发送消息，应该就能收到回复。

**Napcat（通过 OneBot v11 接入 QQ，支持群聊等功能）**

nanobot 通过**正向 WebSocket**（OneBot v11）连接 [Napcat](https://github.com/NapNeko/NapCatQQ) 实例。如果你让自己的 QQ 账户运行在 Napcat 中，并希望完整支持私聊与群聊，请使用这个渠道。

**1. 设置 Napcat**

- 安装并登录 Napcat，然后启用**正向 WebSocket**服务。可参考 [Napcat 官方 Docker 教程](https://github.com/NapNeko/NapCat-Docker)；
- 在 WebUI 中依次打开“网络配置” → “新建” → “WebSocket 服务器”，创建正向 WebSocket 服务。默认 URL 为 `ws://127.0.0.1:3001`；
- 复制正向 WebSocket 服务的 Token；
- 可选：在 WebUI 中打开“系统配置” → “登录配置” → “快速登录 QQ”，让 Napcat 重启后自动登录。

**安装可选渠道依赖**

```bash
nanobot plugins enable napcat
```

**2. 配置**

```json
{
  "channels": {
    "napcat": {
      "enabled": true,
      "wsUrl": "ws://127.0.0.1:3001",
      "accessToken": "YOUR_WEBSOCKET_TOKEN",
      "allowFrom": ["*"],
      "groupPolicy": "mention",
      "groupPolicyOverrides": {
        "123456789": "open",
        "987654321": 0.2
      },
      "welcomeNewMembers": true
    }
  }
}
```

| 配置项 | 作用 |
| --- | --- |
| `wsUrl` | Napcat 正向 WebSocket Endpoint。`accessToken` 会以 Bearer 身份验证形式放入 `Authorization` Header。 |
| `allowFrom` | 允许与 Bot 对话的 QQ 号；`["*"]` 表示任何人。要触发 `welcomeNewMembers`，必须使用 `["*"]`，或把新加入用户包含在列表中。 |
| `groupPolicy` | `"mention"`（默认）：只有被 @ 或有人回复 Bot 自己的消息时才回复；`"open"`：回复每条群消息；也可使用 `[0.0, 1.0]` 范围内的浮点数 `p`：@ 提及和回复 Bot 必定回复，其他群消息以概率 `p` 回复，因此 `0.0` 等同 `"mention"`，`1.0` 等同 `"open"`。私聊不需要 @ 提及，但仍须通过发送者授权或配对审批。 |
| `groupPolicyOverrides` | 可选的逐群 `groupPolicy` 覆盖项，Key 是字符串形式的群 ID。Value 与 `groupPolicy` 结构相同，可以是 `"mention"`、`"open"` 或浮点数；未列出的群使用全局值。 |
| `welcomeNewMembers` | 为 `true` 时，`notice.group_increase` 事件会作为一条合成消息发布到 Bus，让 Agent 欢迎新成员。 |
| `maxImageBytes` | 下载入站图片时的硬性字节上限，默认 20 MB；更大的图片会被丢弃并记录警告。 |

**钉钉**

钉钉使用 **Stream Mode**，不需要公网 IP。

**安装可选渠道依赖**

```bash
nanobot plugins enable dingtalk
```

**1. 创建钉钉 Bot**

- 打开[钉钉开放平台](https://open-dev.dingtalk.com/)；
- 创建应用 → 添加**机器人**能力；
- **配置**：打开 **Stream Mode**；
- **权限**：添加发送消息所需权限；
- 从“凭证”中获取 **AppKey**（Client ID）和 **AppSecret**（Client Secret）；
- 发布应用。

**2. 配置**

```json
{
  "channels": {
    "dingtalk": {
      "enabled": true,
      "clientId": "YOUR_APP_KEY",
      "clientSecret": "YOUR_APP_SECRET",
      "allowFrom": ["YOUR_STAFF_ID"],
      "groupUserIsolation": false
    }
  }
}
```

> `allowFrom`：填入 Staff ID；使用 `["*"]` 允许所有用户。
>
> `groupUserIsolation`：可选，默认为 `false`，即每个群聊共用一个 Session。设为 `true` 后，钉钉群聊中的每个发送者都会使用独立 Session，但回复仍会发回同一个群。

**3. 运行**

```bash
nanobot gateway
```

**Slack**

Slack 使用 **Socket Mode**，不需要公网 URL。

**安装可选渠道依赖**

```bash
nanobot plugins enable slack
```

**1. 创建 Slack App**

- 打开 [Slack API](https://api.slack.com/apps) → **Create New App** → “From scratch”；
- 输入名称并选择 Workspace。

**2. 配置 App**

- **Socket Mode**：打开 → 生成带 `connections:write` Scope 的 **App-Level Token** → 复制 `xapp-...`；
- **OAuth & Permissions**：添加 Bot Scope：`chat:write`、`reactions:write`、`app_mentions:read`、`files:read`、`files:write`、`channels:history`、`groups:history`、`im:history`、`mpim:history`；
- **Event Subscriptions**：打开 → 订阅 Bot Event：`message.im`、`message.channels`、`app_mention` → Save Changes；
- **App Home**：滚动到 **Show Tabs** → 启用 **Messages Tab** → 勾选 **“Allow users to send Slash commands and messages from the messages tab”**；
- **Install App**：单击 **Install to Workspace** → 授权 → 复制 **Bot Token**（`xoxb-...`）。

> nanobot 读取用户发送的文件需要 `files:read`，发送图片、视频等文件需要 `files:write`。以后补加任一 Scope 时，请把 Slack App 重新安装到 Workspace，并重启 nanobot，让它使用更新后的 Bot Token。

**3. 配置 nanobot**

```json
{
  "channels": {
    "slack": {
      "enabled": true,
      "botToken": "xoxb-...",
      "appToken": "xapp-...",
      "dm": {
        "policy": "allowlist",
        "allowFrom": ["YOUR_SLACK_USER_ID"]
      },
      "groupPolicy": "mention"
    }
  }
}
```

**4. 运行**

```bash
nanobot gateway
```

白名单中的 Slack 用户可以直接私聊 Bot，其他私聊发送者会收到配对码。群聊访问单独控制：使用 `groupPolicy: "mention"` 时，任何成员都可以在 Bot 可见的频道中 @ 它。只需要私聊时，将 `groupPolicy` 设为 `"allowlist"`，并保持 `groupAllowFrom` 为空。

> [!TIP]
>
> - `groupPolicy`：`"mention"`（默认，仅在被 @ 时回复）、`"open"`（回复所有 Channel 消息）或 `"allowlist"`（通过 `groupAllowFrom` 限制为指定 Channel）。
> - `groupAllowFrom`：当 `groupPolicy` 为 `"allowlist"` 时，Bot 可以回复的 Channel ID。
> - `groupRequireMention`：当它为 `true` 且 `groupPolicy` 为 `"allowlist"` 时，Bot 只在 `groupAllowFrom` 中的 Channel 被 @ 时回复，而不是回复其中每条消息。它对 `"mention"` 和 `"open"` 无效。用它可以把 Bot 限制到批准的 Channel，同时保持只在被提及时回复。
> - 私聊 Policy 默认开放。设置 `"dm": {"enabled": false}` 可以关闭私聊。

**Email**

请为 nanobot 准备一个独立邮箱账户。它通过 **IMAP** 轮询收件箱，再通过 **SMTP** 回复，就像一位私人邮件助理。

**1. 获取凭据（以 Gmail 为例）**

- 为 Bot 创建专用 Gmail 账户，例如 `[email protected]`；
- 开启两步验证，再创建一个 [App Password](https://myaccount.google.com/apppasswords)；
- IMAP 和 SMTP 都使用这个 App Password。

**2. 配置**

> - 必须把 `consentGranted` 设为 `true` 才允许访问邮箱。这是一道安全开关，设为 `false` 会完全停用。
> - `allowFrom`：填入允许的邮箱地址；使用 `["*"]` 接受任何人的邮件。
> - `trustedAuthservIds`：接收邮件服务添加的准确 `authserv-id` 值。只要 `verifyDkim` 或 `verifySpf` 处于开启状态，就必须设置。Gmail 通常使用 `mx.google.com`；其他服务请检查收到邮件的原始头信息。邮件服务必须在最前面添加一个合并的验证结果，并移除入站邮件中冒用相同身份的头信息；重复的可信结果会被拒绝。已有安装在重新启用验证型邮件轮询前，应先完成 [v0.3.5 升级步骤](../guides/email-ai-agent.md#upgrading-to-v035)。
> - `smtpUseTls` 和 `smtpUseSsl` 的默认值分别为 `true`、`false`，正好适用于 Gmail（587 端口 + STARTTLS），无需重复设置。
> - 如果只想让 nanobot 阅读或分析邮件，不希望自动回复，请设置 `"autoReplyEnabled": false`。
> - `postAction`：处理邮件后的可选动作，可以是 `"delete"` 或 `"move"`，默认为 `null`。只有邮件被接受并成功送入 AI Pipeline 后才会执行。
> - `postActionMoveMailbox`：`postAction` 为 `"move"` 时的目标 Mailbox，例如 `"Processed"` 或 `"[Gmail]/Trash"`。
> - `postActionIgnoreSkipped`：为 `true`（默认）时，跳过的邮件不执行移动或删除。
> - `postActionExpunge`：为 `true` 时，如果按 UID Expunge 不可用或失败，渠道可以回退到对整个 Mailbox 执行 `EXPUNGE`，默认为 `false`。只有缺少现代 UIDPLUS 支持的老旧 IMAP 服务才需要开启。这个回退操作会永久清除 Mailbox 中**所有**标记为删除的邮件，包括并非由 Agent 处理的邮件。所有现代 IMAP 服务都可以安全地保持关闭。
> - `allowedAttachmentTypes`：保存 MIME 类型匹配的入站附件。`["*"]` 表示全部，例如 `["application/pdf", "image/*"]`；默认 `[]` 表示关闭附件。
> - `maxAttachmentSize`：每个附件的最大字节数，默认 `2000000`，即 2 MB。
> - `maxAttachmentsPerEmail`：每封邮件最多保存的附件数，默认为 `5`。

```json
{
  "channels": {
    "email": {
      "enabled": true,
      "consentGranted": true,
      "imapHost": "imap.gmail.com",
      "imapPort": 993,
      "imapUsername": "[email protected]",
      "imapPassword": "your-app-password",
      "smtpHost": "smtp.gmail.com",
      "smtpPort": 587,
      "smtpUsername": "[email protected]",
      "smtpPassword": "your-app-password",
      "fromAddress": "[email protected]",
      "allowFrom": ["[email protected]"],
      "trustedAuthservIds": ["mx.google.com"],
      "postAction": "move",
      "postActionMoveMailbox": "[Gmail]/Trash",
      "postActionIgnoreSkipped": true,
      "postActionExpunge": false,
      "allowedAttachmentTypes": ["application/pdf", "image/*"]
    }
  }
}
```

**3. 运行**

```bash
nanobot gateway
```

**微信（Weixin）**

微信渠道通过 ilinkai 个人微信 API，使用 **HTTP Long Polling** 和二维码登录，不需要本地微信桌面客户端。

**1. 启用微信支持**

```bash
nanobot plugins enable weixin
```

**2. 配置**

```json
{
  "channels": {
    "weixin": {
      "enabled": true,
      "allowFrom": ["YOUR_WECHAT_USER_ID"]
    }
  }
}
```

> - `allowFrom`：填入 nanobot 日志中显示的微信 Sender ID；使用 `["*"]` 允许所有用户。
> - `token`：可选。省略时请交互登录，nanobot 会替你保存 Token。
> - `routeTag`：可选。上游 Weixin 部署需要请求路由时，nanobot 会把它作为 `SKRouteTag` Header 发送。
> - `stateDir`：可选。默认为 nanobot Runtime 中保存 Weixin 状态的目录。
> - `pollTimeout`：可选的 Long Polling 超时时间，单位为秒。

**3. 登录**

```bash
nanobot channels login weixin
```

要忽略已保存 Token 并重新验证，请加上 `--force`：

```bash
nanobot channels login weixin --force
```

**4. 运行**

```bash
nanobot gateway
```

**企业微信**

> 这里使用 [wecom-aibot-sdk-python](https://github.com/chengyongru/wecom_aibot_sdk)，它是官方 [@wecom/aibot-node-sdk](https://www.npmjs.com/package/@wecom/aibot-node-sdk) 的社区 Python 版本。
>
> 该渠道使用 **WebSocket** 长连接，不需要公网 IP。

**1. 启用企业微信支持**

```bash
nanobot plugins enable wecom
```

**2. 创建企业微信 AI Bot**

打开企业微信管理后台 → 智能机器人 → 创建机器人 → 选择带**长连接**的 **API 模式**。复制 Bot ID 和 Secret。

**3. 配置**

```json
{
  "channels": {
    "wecom": {
      "enabled": true,
      "botId": "your_bot_id",
      "secret": "your_bot_secret",
      "allowFrom": ["your_id"]
    }
  }
}
```

**4. 运行**

```bash
nanobot gateway
```

**Microsoft Teams**（MVP，仅支持私聊）

> 支持带 Tenant 的 OAuth、私聊文本收发和 Conversation Reference 持久化。
> 使用公网 HTTPS Webhook，不使用 WebSocket，因此需要 Tunnel 或反向代理。

**1. 启用 Microsoft Teams 支持**

```bash
nanobot plugins enable msteams
```

**2. 创建 Teams / Azure Bot App Registration**

创建或复用 Microsoft Teams / Azure Bot App Registration。把 Bot Messaging Endpoint 设为一个以 `/api/messages` 结尾的公网 HTTPS URL。

**3. 配置**

```json
{
  "channels": {
    "msteams": {
      "enabled": true,
      "appId": "YOUR_APP_ID",
      "appPassword": "YOUR_APP_SECRET",
      "tenantId": "YOUR_TENANT_ID",
      "host": "0.0.0.0",
      "port": 3978,
      "path": "/api/messages",
      "allowFrom": ["*"],
      "replyInThread": true,
      "mentionOnlyResponse": "Hi — what can I help with?",
      "validateInboundAuth": true,
      "refTtlDays": 30,
      "pruneWebChatRefs": true,
      "pruneNonPersonalRefs": true,
      "refTouchIntervalS": 300
    }
  }
}
```

> - `replyInThread: true`：保存了 `activity_id` 时，回复触发这次处理的 Teams Activity。
> - `mentionOnlyResponse`：用户只发送 Bot 提及（`<at>Nanobot</at>`）时，nanobot 实际收到的内容。设为 `""` 会忽略只有提及、没有正文的消息。
> - `validateInboundAuth: true`：验证入站 Bot Framework Bearer Token，包括签名、Issuer、Audience、有效期和 `serviceUrl`。这是公网部署的安全默认值。只有本地开发或严格受控测试才应设为 `false`。
> - `refTtlDays`：默认 `30`，决定存储的 Conversation Ref 经过多少天后可以清理。
> - `pruneWebChatRefs`：默认 `true`，丢弃 Service URL 为 `webchat.botframework.com` 的 Ref。
> - `pruneNonPersonalRefs`：默认 `true`，丢弃 `conversation_type` 不是 `personal` 的 Ref。
> - `refTouchIntervalS`：默认 `300`，限制成功发送后为活动 Ref 刷新 `updated_at` 的频率。

**4. 运行**

```bash
nanobot gateway
```

**Signal**

Signal 渠道使用 HTTP 模式下的 **signal-cli** Daemon：通过 SSE 接收消息，通过 JSON-RPC 发送。

**1. 安装 signal-cli**

安装 [signal-cli](https://github.com/AsamK/signal-cli) 并注册手机号码：

```bash
signal-cli -u +1234567890 register
signal-cli -u +1234567890 verify <CODE>
```

启动 Daemon：

```bash
signal-cli -a +1234567890 daemon --http localhost:8080
```

**2. 配置**

```json
{
  "channels": {
    "signal": {
      "enabled": true,
      "phoneNumber": "+1234567890",
      "daemonHost": "localhost",
      "daemonPort": 8080,
      "dm": {
        "enabled": true,
        "policy": "open"
      },
      "group": {
        "enabled": true,
        "policy": "open",
        "requireMention": true
      }
    }
  }
}
```

> - `phoneNumber`：已经注册的 Signal 手机号码。
> - `daemonHost` / `daemonPort`：signal-cli Daemon 的监听位置，默认为 `localhost:8080`。
> - `dm.policy`：`"open"` 表示任何人都可以私聊，`"allowlist"` 表示只允许列出的号码或 UUID。使用 `"allowlist"` 时，不在列表中的私聊发送者会收到配对码。
> - `dm.allowFrom`：DM Policy 为 `"allowlist"` 时允许的手机号码或 UUID 列表。
> - `group.policy`：`"open"` 表示所有群，`"allowlist"` 表示只允许列出的 Group ID。
> - `group.requireMention`：为 `true`（默认）时，Bot 只在群内被 @ 时回复。
> - `group.allowFrom`：Group Policy 为 `"allowlist"` 时允许的 Group ID 列表。
> - `attachmentsDir`：覆盖 signal-cli 保存入站附件的目录。默认值是 `~/.local/share/signal-cli/attachments`，即 Linux 默认目录。如果 signal-cli 使用自定义 `XDG_DATA_HOME`，或运行在 macOS/Windows 上，请设置它。
> - `groupMessageBufferSize`：为了上下文而保留的近期群消息数量，默认为 `20`，必须大于 0。

**3. 运行**

```bash
nanobot gateway
```

> [!TIP]
> 连接断开后，渠道会以指数退避方式自动重新连接 signal-cli Daemon。
> Bot 回复中的 Markdown 会自动转换为 Signal 文本样式，包括粗体、斜体和代码等。
