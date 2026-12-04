# 连接 WhatsApp Agent Platform

本指南使用 `whatsapp_agent` 渠道，通过 **WhatsApp 官方 Agent Platform** API 连接 nanobot。智能体会作为独立聊天出现在 WhatsApp 中，只与你对话。

nanobot 是独立的第三方项目，不是 WhatsApp 的产品。使用这个 API 不代表获得 WhatsApp 的背书。

\*\*连接前请注意：\*\*智能体聊天不提供端到端加密。nanobot 和你配置的模型提供商会处理这些消息。在发送敏感信息前，请阅读 [WhatsApp 第三方智能体条款](https://www.whatsapp.com/legal/third-party-agents-terms)以及模型提供商的数据政策。

这与 [`whatsapp`](whatsapp-ai-agent.md) 渠道使用的是不同产品。

## 选择哪种 WhatsApp 渠道

|  | `whatsapp_agent`（本指南） | `whatsapp` |
| --- | --- | --- |
| 连接方式 | 官方智能体 API 令牌 | 通过二维码关联 WhatsApp 设备 |
| API | `https://api.whatsapp.com/agent/v1` | Neonize 设备会话 |
| 对话对象 | 仅智能体的创建者，也就是你 | 已关联设备可访问的聊天和群组 |
| 群组 | 不支持 | 支持 |
| 消息传输 | 长轮询 `GET /updates` | 设备连接 |
| 端到端加密 | **不提供**，智能体聊天由 Meta 管理 | 提供，与关联设备相同 |
| 可用范围 | 部分国家，依账号开放 | WhatsApp 能关联设备的地区 |
| 账号风险 | 官方支持的接口 | 使用非官方关联设备协议 |

如果只想通过 WhatsApp 的智能体 API 连接自己的 nanobot，不需要群组访问，可选择 `whatsapp_agent`。它限制了渠道能访问哪些 WhatsApp 聊天，但不会将 nanobot 的工具隔离在沙箱中。如果需要群组、更广泛的媒体支持，或者所在国家尚未开放 Agent Platform，请继续使用 `whatsapp`。

两种渠道可以同时启用，并使用不同的名称和访问规则。

## 完成后的状态

- 在 `config.json` 中启用 `whatsapp_agent` 渠道
- 从 WhatsApp 设置创建一个智能体
- 将智能体的 API 令牌保存到 nanobot
- 批准一个发送者

## 准备条件

- nanobot 已能在本地正常回复：

```bash
nanobot agent -m "Hello!"
```

- WhatsApp 账号中已出现 **Settings → Agents**。此功能仅在部分国家开放，你的账号可能还没有这个入口。
- 一台能持续运行 `nanobot gateway` 的机器。只需要出站连接，不需要入站 webhook 或公网 URL。

## 第一步：在 WhatsApp 中创建智能体

1. 打开 WhatsApp，进入 **Settings → Agents → Create an agent**。
2. 设置显示名称和头像。
3. 打开智能体聊天，进入 **Chat info → API key**。
4. 复制密钥。这就是智能体的 API 令牌。

一个 WhatsApp 账号最多可以连接五个智能体。令牌之后只有重新生成时才会再次显示；重新生成会立即使旧令牌失效。如果卸载了 WhatsApp，请重新生成令牌。

## 第二步：启用渠道

这个渠道只使用 nanobot 的核心依赖，无需额外安装可选依赖：

```bash
nanobot plugins enable whatsapp_agent
```

也可以直接编辑 `~/.nanobot/config.json`：

```json
{
  "channels": {
    "whatsapp_agent": {
      "enabled": true,
      "token": "<AGENT_API_TOKEN>"
    }
  }
}
```

条件允许时，将令牌放在环境变量中，再从配置引用，而不是直接写入文件：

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

## 第三步：运行并测试

```bash
nanobot gateway
```

在 WhatsApp 中打开智能体聊天并发送消息。智能体会在同一聊天中回复，使用与 CLI 和 WebUI 相同的模型、工作区、记忆和工具。

## 访问控制

Agent Platform 已将对话限制为智能体的创建者，也就是你。`allowFrom` 是可选的第二层本地检查。

`allowFrom` 为空时，尚未获准的发送者会收到配对码。在可信的本地入口批准它：

```bash
nanobot agent -m "/pairing approve ABCD-EFGH"
```

发送者标识的格式是 `user:<id>`。不要根据它的内容作推断，也不要分享。优先使用配对而不是将标识写死，因为更换手机号或重新注册账号后，标识可能变化。nanobot 会保存最新标识并用它发送回复。

## 配置参考

| 配置项 | 默认值 | 含义 |
| --- | --- | --- |
| `enabled` | `false` | 在 gateway 启动时加载渠道。 |
| `token` | — | 智能体的 API 令牌，必填。 |
| `allowFrom` | `[]` | 额外的本地允许列表，填写 `user:<id>` 或 `["*"]`。为空时只接受已配对的发送者。 |
| `stateDir` | `~/.nanobot/whatsapp-agent` | 持久化轮询游标和去重状态的目录。 |
| `pollTimeout` | `25` | 长轮询等待时间，单位为秒，范围为 0–25。 |
| `markRead` | `true` | 为收到的消息发送已读回执。 |
| `typingIndicator` | `true` | 智能体工作时显示“正在输入”。 |
| `downloadMedia` | `true` | 下载收到的图片、音频、视频、文档和贴纸。 |
| `deleteMediaAfterDownload` | `false` | 下载完成后删除服务器副本。 |
| `maxMediaMb` | `16` | 收发媒体的本地大小上限，单位为 MB。 |
| `retryAmbiguousSends` | `false` | 重试结果不确定的发送，例如 HTTP 500 或读取超时。见“发送与重试”。 |
| `sendProgress` | `false` | 发送智能体进度消息。默认关闭，因为每条都占用发送额度。 |
| `sendToolHints` | `false` | 发送工具调用提示，出于同样原因默认关闭。 |

## 媒体

收到的媒体会先下载，再校验 WhatsApp 提供的摘要，随后存入渠道的媒体目录，并像其他渠道的媒体一样交给智能体。

- 图片：JPEG、PNG，上限 5 MB。
- 贴纸：WebP，上限 500 KB。
- 视频、音频、文档和通用文件：上限 16 MB。
- 配置了转录提供商时，语音消息会转成文字；音频文件仍保留为附件。

发送媒体时，先上传文件，再以对应的消息类型发送。超过配置上限或平台类型上限的文件会被跳过，并在日志中记录错误，不会导致整条回复失败。平台支持列表以外的格式会作为通用文件附件发送。

注意，智能体发送的音频会显示为普通文件附件，而不是 WhatsApp 的语音消息气泡。

平台只允许接收表情回应，API 不支持发送。nanobot 会读取收到的回应，包括表示撤销回应的空表情，但不会将它变成一次智能体执行，因此表情回应不会触发回复。收发双方的媒体在平台存储 30 天后过期；nanobot 会在本地保留下载的文件，也可以通过 `deleteMediaAfterDownload` 删除服务器副本。

## 发送与重试

是否可以安全重试，取决于平台返回的发送结果：

- **触发限流或明确“未接受投递”**（`429`、`503`）：消息尚未发送，nanobot 会退避后重试。
- **普通 `500`、连接中断或读取超时**：无法确定 WhatsApp 是否已投递。nanobot 默认**不重试**，因为重复消息可能比漏掉一条回复更令人困扰。如果宁可承担重复风险，也不想承担丢失风险，可以将 `retryAmbiguousSends` 设为 `true`。

超过 4096 个字符的回复会拆成多条消息，按顺序发送。第一段引用正在回复的消息。重试会从失败的消息段或附件继续，不会重新发送此前已被接受的部分。此进度只保存在当前投递的内存中，不是持久化出站队列。

每个智能体令牌只能有一个轮询进程。使用同一令牌启动第二个 gateway 时，旧轮询会收到 `409`；nanobot 会明确记录日志并退避。请为每个智能体只运行一个 gateway 实例。

## 运行注意事项

- \*\*限流。\*\*每个智能体每分钟允许 12 次发送、12 次已读回执、15 次轮询和 12 次媒体请求。nanobot 会按各方法自己的限制控制节奏，重试也计入同一额度，因此进度消息默认关闭。
- \*\*持久化游标。\*\*nanobot 在处理消息前记录消息 ID，每批完成后保存服务器游标。重启后会根据已记录的 ID 去重。如果在记录和分发之间崩溃，该消息可能丢失；这不是“恰好一次”投递。如果无法保存状态，渠道会停止，而不是继续确认更多消息。
- \*\*保留时间。\*\*WhatsApp 保留更新 30 天。首次运行时，nanobot 保存当前时间，从 `offset=0` 开始读取，丢弃早于该时间或没有时间戳的消息，以避免空轮询后的遗漏。请保持 gateway 的时钟同步。时间戳精确到秒，因此启动当秒的消息会包含在内。大量历史积压可能延迟第一条回复。重启保留原来的起始时间和游标；更换令牌会重新设置起始时间。
- \*\*无效令牌。\*\*WhatsApp 拒绝令牌后，渠道会停止并记录可操作的错误信息，不会无限重试。
- \*\*定时结果。\*\*如果结果在渠道连接或获知创建者标识之前到达，它会留在 gateway 的待投递队列中。连接后可以发送已保存的结果，无需重新执行任务。已经发送部分内容后再断线，会记录为结果未知，不会自动重放。
- \*\*隐私。\*\*智能体对话不提供端到端加密。nanobot 会处理消息并发送给你配置的模型提供商。下载的附件和会话历史可能保留在 nanobot 主机上。其他 WhatsApp 聊天不受影响。不要用此渠道传输必须端到端加密的数据。

## 故障排查

| 现象 | 原因 | 处理方式 |
| --- | --- | --- |
| 找不到 `Settings → Agents` | 你的国家或账号尚未开放此功能 | 改用 `whatsapp` 渠道 |
| 显示“API token was rejected” | 令牌已轮换、撤销或输入有误 | 在智能体的聊天信息中重新生成，并更新配置 |
| 日志中出现 `409` | 两个 gateway 共用一个智能体令牌 | 每个智能体只运行一个 gateway |
| 智能体从不回复 | 尚未收到入站消息，因此不知道接收者 | 先给智能体发送一条消息 |
| 媒体消息只显示占位内容 | 下载失败、摘要不匹配或文件超限 | 检查日志，重新发送文件 |
| 回复延迟 | 本轮执行超过 25 秒的输入状态窗口 | 属于预期情况，回复仍会送达 |

## 下一步

- [聊天应用参考](../getting-started/chat-apps.md)
- [配对](../use-nanobot/configuration.md#pairing)
- [WhatsApp 官方智能体帮助](https://faq.whatsapp.com/1050934623978152)
- [安全使用本地 AI 智能体](secure-local-ai-agent.md)
