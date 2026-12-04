# WebSocket

nanobot 可以作为 WebSocket 服务端运行，让网页应用、CLI 或脚本等外部客户端通过持久连接与 Agent 实时交互。

## 你能用它做什么

- 通过 WebSocket 进行双向实时通信；
- 流式接收 Agent 回复，而不必等待完整结果；
- 使用静态 Token 或短期签发的 Token 验证身份；
- 在一条连接中并行运行多个 `chat_id`；
- 使用 WSS，并强制最低 TLS 版本为 TLSv1.2；
- 通过 `allowFrom` 限制客户端；
- 自动清理已经断开的连接。

## 快速开始

### 1. 设置渠道

普通浏览器使用运行 `nanobot webui` 即可，启动器会准备本地渠道并打开工作台，模型在 **Settings → Models** 配置。下面的监听和协议字段用于自定义客户端与部署，没有图形编辑入口。

WebSocket 渠道默认已经启用。只需在 `channels.websocket` 下填写你想覆盖的字段：

```json
{
  "channels": {
    "websocket": {
      "host": "127.0.0.1",
      "port": 8765,
      "path": "/",
      "tokenIssuePath": "/auth/token",
      "tokenIssueSecret": "your-webui-password",
      "websocketRequiresToken": true,
      "allowFrom": ["*"],
      "streaming": true
    }
  }
}
```

### 2. 应用配置

将 `your-webui-password` 替换为私有密钥。已有网关运行时，重启持有这份配置的网关；没有运行时，从同一安装、同一配置启动：

```bash
nanobot gateway
```

连接客户端期间保持网关运行，在另一个终端操作。

### 3. 获取令牌并连接

上面的密钥用于授权签发，不是已签发的连接令牌。每次 WebSocket 连接都需要新的单次令牌。下面两种客户端任选一种，均使用第一步配置的 `/auth/token`。

安装了 `curl` 与 `websocat` 时：

```bash
# Replace the example secret with the value saved in your config.
curl --fail -H "Authorization: Bearer your-webui-password" http://127.0.0.1:8765/auth/token
# Copy the returned token into the URL; keep the whole URL quoted.
websocat "ws://127.0.0.1:8765/?client_id=alice&token=TOKEN_FROM_RESPONSE"
```

收到 `ready` 后发送 `{"content":"Hello nanobot!"}`。重连前重新获取令牌，不要分享密钥或带令牌的地址。

也可以在安装了 `websockets` 的 Python 环境中运行下例。它询问已配置的密钥、获取令牌，并持续输出服务端事件，直到按 Ctrl+C：

```python
import asyncio
import json
from getpass import getpass
from urllib.parse import urlencode
from urllib.request import Request, urlopen

import websockets

request = Request(
    "http://127.0.0.1:8765/auth/token",
    headers={"Authorization": "Bearer " + getpass("WebSocket token-issue secret: ")},
)
with urlopen(request, timeout=10) as response:
    token = json.load(response)["token"]

async def main():
    query = urlencode({"client_id": "alice", "token": token})
    async with websockets.connect("ws://127.0.0.1:8765/?" + query) as ws:
        print(json.loads(await ws.recv()))  # ready event
        await ws.send(json.dumps({"content": "Hello nanobot!"}))
        async for frame in ws:
            print(json.loads(frame))

asyncio.run(main())
```

## 连接地址

```text
ws://{host}:{port}{path}?client_id={id}&token={token}
```

| 参数 | 是否必填 | 说明 |
| --- | --- | --- |
| `client_id` | 否 | 用于 `allowFrom` 授权的客户端标识。不填写时会自动生成 `anon-xxxxxxxxxxxx`；最长保留 128 个字符。 |
| `token` | 视配置而定 | 身份验证 Token。`websocketRequiresToken` 为 `true`，或配置了静态 `token` 时必须提供。 |

## 传输协议

服务端事件是带有 `event` 字段的 JSON 文本帧。客户端可以发送下文的结构化信封或旧版纯文本。

### 服务端 → 客户端

**`ready`** — 连接建立后立即发送：

```json
{
  "event": "ready",
  "chat_id": "uuid-v4",
  "client_id": "alice"
}
```

**`message`** — Agent 的完整回复：

```json
{
  "event": "message",
  "chat_id": "uuid-v4",
  "text": "Hello! How can I help?",
  "media": ["/tmp/image.png"],
  "reply_to": "msg-id"
}
```

只有确实存在对应内容时，才会包含 `media` 和 `reply_to`。

**`delta`** — 一段流式文本，仅在 `streaming: true` 时发送：

```json
{
  "event": "delta",
  "chat_id": "uuid-v4",
  "text": "Hello",
  "stream_id": "s1"
}
```

**`stream_end`** — 表示当前流式片段已经结束：

```json
{
  "event": "stream_end",
  "chat_id": "uuid-v4",
  "stream_id": "s1"
}
```

**`reasoning_delta`** — 当前 Assistant Turn 中的一段模型推理或思考内容。它与 `delta` 类似，但目标是答案上方的推理气泡，而不是答案正文：

```json
{
  "event": "reasoning_delta",
  "chat_id": "uuid-v4",
  "text": "Let me decompose ",
  "stream_id": "r1"
}
```

**`reasoning_end`** — 当前推理流的结束标记。WebUI 收到它后，会锁定原位气泡，并把带微光效果的标题切换为静态折叠状态：

```json
{
  "event": "reasoning_end",
  "chat_id": "uuid-v4",
  "stream_id": "r1"
}
```

只有渠道的 `showReasoning` 为 `true`（默认值），而且模型确实返回了推理内容时，才会发送推理 Frame。DeepSeek-R1、Kimi、MiMo、OpenAI 推理模型、Anthropic Extended Thinking，以及内嵌 `<think>` 或 `<thought>` 标签的内容都可能产生推理 Frame；不提供推理内容的模型不会发送任何 `reasoning_delta`。

**`runtime_model_updated`** — Gateway 默认 Runtime 发生变化，或配置重载要求客户端刷新模型目录时广播：

```json
{
  "event": "runtime_model_updated",
  "model_name": "openai/gpt-4.1-mini",
  "model_preset": "fast"
}
```

没有启用具名 Preset 时，消息中不会出现 `model_preset`。WebUI 客户端使用这个事件，在默认 Runtime 或配置变化后刷新模型设置。`/model <preset>` 只作用于当前 Session；它通过 `session_updated` 以及 Session 记录中的 `model_preset` 字段体现，而不是通过这个全局事件广播。

**`pairing_changed`** — 进程内配对状态变化后，只发送给已认证 WebUI 连接：

```json
{"event":"pairing_changed"}
```

事件不含配对码或账号数据。通过 `GET /api/settings/pairing` 读取当前状态；通知不会重放，首次连接和重连都需要读取新快照。现有轮询仍会发现其他进程的修改及过期请求，批准、拒绝和认证规则不变。

**`attached`** — 对 `new_chat` 或 `attach` 入站 Envelope 的确认，详见[一条连接承载多个聊天](#multi-chat-multiplexing)：

```json
{"event": "attached", "chat_id": "uuid-v4"}
```

**`error`** — 入站 Envelope 格式不正确时返回的非致命错误，连接仍会保持：

```json
{"event": "error", "detail": "invalid chat_id"}
```

### 客户端 → 服务端

\*\*旧格式（默认聊天）：\*\*可以发送纯字符串，也可以发送带有已识别文本字段的 JSON 对象：

```json
"Hello nanobot!"
```

```json
{"content": "Hello nanobot!"}
```

可识别字段依次为 `content`、`text`、`message`。无法解析的 JSON 会被当作纯文本。这些 Frame 都会路由到当前连接的默认 `chat_id`，也就是 `ready` 事件中公布的 ID。

\*\*类型化 Envelope（多个聊天）：\*\*任何带有字符串 `type` 字段的 JSON 对象都会被视为类型化 Envelope：

| `type` | 字段 | 作用 |
| --- | --- | --- |
| `new_chat` | — | 服务端生成新的 `chat_id`，让当前连接订阅它，并用 `attached` 确认。 |
| `attach` | `chat_id` | 订阅已有的 `chat_id`，例如页面刷新后重新连接；用 `attached` 确认。 |
| `message` | `chat_id`、`content` | 向 `chat_id` 发送 `content`。首次使用时会自动 Attach，无需先显式发送 `attach`。 |

完整流程请查看[一条连接承载多个聊天](#multi-chat-multiplexing)。

### 二进制附件（WebUI 与 TUI）

网关声明能力 `webui.attachments.binary.v1`，WebUI 协议 1 与终端协议不变。内置客户端使用同一监听端口上的 HTTP 上传。授权握手后，`ready` 中的 `upload` 对象包含 `path: "/api/attachments"` 和不透明的 `token`。它是绑定当前连接的短期上传凭证，不是一次性握手令牌、API 令牌或客户端指定的 `client_id`。

1. 向声明路径 `POST` 原始文件字节，携带 `Authorization: Bearer <upload token>`、文件的 `Content-Type` 和准确的 `Content-Length`。`X-Attachment-Name` 可携带百分号编码的显示文件名。不接受压缩请求体或分块传输编码。
2. 响应为 `201 {"reference": "<opaque reference>"}`，再用小型 WebSocket 消息引用上传结果：

   ```json
   {"type":"message","chat_id":"chat-id","content":"Inspect this","webui":true,"turn_id":"unique-turn-id","media":[{"reference":"opaque-reference","name":"report.pdf"}]}
   ```
3. 收到 `message_accepted` 后再清除草稿和本地预览。确认前断连意味着投递结果不确定，不应直接丢弃草稿。重连会获得新上传凭证，旧连接尚未提交的引用不能复用。网关在十分钟的有界内存重试窗口内，对已接受的相同 `(chat_id, turn_id)` 只再次确认，不重复派发。

上传沿用图片、文档和视频 MIME 允许列表，单文件、数量与总大小限制独立于 `maxMessageBytes`。整个上传五分钟超时，连续三十秒无新数据也超时。不支持断点续传，重试需要重传整个文件。

WebUI、TUI 和网关应一起更新。已有消息和附件无需迁移；新客户端必须使用 HTTP 上传，不再接受消息中的 `media.data_url`。本地预览和独立音频转写协议不变。

反向代理需要把 `POST /api/attachments` 及其认证头转发给网关，并允许配置的文件大小。同源浏览器上传带上边缘认证所需 Cookie；跨域上传不带 Cookie。不要为该凭证接口开启公开 CORS。

从本地 WebUI 打开远程主机时，本地安装与远程网关都需更新才能使用二进制附件。旧主机仍可进行文本聊天和 HTTP 读取。

## 配置项

字段位于 `config.json` 的 `channels.websocket`。不识别的选项继续按原行为忽略，不会阻止启动；以下有效选项仍会验证。

### 连接

| 字段 | 类型 | 默认值 | 作用 |
| --- | --- | --- | --- |
| `enabled` | bool | `true` | 启用 WebSocket 服务端。只有在确定不需要内置 WebUI/WebSocket 入口时才应设为 `false`。 |
| `host` | string | `"127.0.0.1"` | 监听地址。要接受外部连接可使用 `"0.0.0.0"`。 |
| `port` | int | `8765` | 监听端口。 |
| `path` | string | `"/"` | WebSocket Upgrade 路径。末尾的斜杠会被规范化，根路径 `/` 会保留。 |
| `publicWsUrl` | string | `""` | `/webui/bootstrap` 返回的准确公网 `ws://` 或 `wss://` 地址。反向代理使用源站 `Host` 转发时可设置，如 `wss://claw.example.com/`，路径必须匹配 `path`。 |
| `maxMessageBytes` | int | `37748736` | 入站 WebSocket 帧最大字节数，范围 1 KB 至 40 MB，保留原 36 MB 默认值。HTTP 二进制附件不计入该限制，旧的 1 MB 设置不会再阻止较大附件。 |

### 身份验证

| 字段 | 类型 | 默认值 | 作用 |
| --- | --- | --- | --- |
| `token` | string | `""` | 静态共享密钥，通过 `?token=<value>` 提交并以抵抗时序攻击的方式比较。也接受签发令牌；通过可信代理断言认证时不需要该令牌。 |
| `websocketRequiresToken` | bool | `true` | 没有静态 `token` 时仍要求有效签发令牌，除非 `trustedProxyAuth` 已认证直接代理。只有明确限定为可信同机开发且不转发端口时，才设为 `false` 允许无认证连接。 |
| `tokenIssuePath` | string | `""` | 签发短期 Token 的 HTTP 路径，不能与 `path` 相同。详见 [Token 签发](#token-issuance)。 |
| `tokenIssueSecret` | string | `""` | 签发接口所需密钥。留空时任何客户端可从 `tokenIssuePath` 获取连接令牌，并记录警告。`/webui/bootstrap` 为本地或密钥认证请求签发令牌；可信代理请求不获取 bootstrap 或 API 令牌。 |
| `trustedProxyAuth` | object 或 `null` | `null` | 为直接连接的代理提供可选双条件免令牌认证：来源匹配 `trustedPeerCidrs` 且 `assertionHeader` 值非空。只有 CIDR 匹配不能授权 bootstrap、WebSocket 或 API。 |
| `trustedProxyAuth.trustedPeerCidrs` | CIDR 字符串列表 | — | 可提供断言的直接 TCP 对端网络，支持 IPv4、IPv6 和 IPv4 映射 IPv6。拒绝 `0.0.0.0/0`、`::/0` 等全网范围。 |
| `trustedProxyAuth.assertionHeader` | string | — | 身份代理认证后注入的头。拒绝 `Host`、`Forwarded`、`X-Forwarded-*`、`X-Real-IP`、`CF-Connecting-IP` 等路由或客户端元数据头。nanobot 信任允许头的非空值，不做密码学验证。 |
| `tokenTtlS` | int | `300` | 签发 Token 的有效期，单位为秒，有效范围为 30 至 86,400。 |

### 访问控制

| 字段 | 类型 | 默认值 | 作用 |
| --- | --- | --- | --- |
| `allowFrom` | string 列表 | `["*"]` | 允许的 `client_id`。`"*"` 表示全部允许，`[]` 表示全部拒绝。 |

### 流式输出

| 字段 | 类型 | 默认值 | 作用 |
| --- | --- | --- | --- |
| `streaming` | bool | `true` | 启用流式模式。Agent 会发送 `delta` 和 `stream_end` Frame，而不是一条完整的 `message`。 |

### 保持连接

| 字段 | 类型 | 默认值 | 作用 |
| --- | --- | --- | --- |
| `pingIntervalS` | float | `20.0` | WebSocket Ping 间隔，单位为秒，有效范围为 5 至 300。 |
| `pingTimeoutS` | float | `20.0` | 等待 Pong 的时间；超时后关闭连接。单位为秒，有效范围为 5 至 300。 |

### TLS/SSL

| 字段 | 类型 | 默认值 | 作用 |
| --- | --- | --- | --- |
| `sslCertfile` | string | `""` | TLS 证书文件路径，格式为 PEM。必须同时设置 `sslCertfile` 和 `sslKeyfile` 才会启用 WSS。 |
| `sslKeyfile` | string | `""` | TLS 私钥文件路径，格式为 PEM。最低允许的 TLS 版本为 TLSv1.2。 |

## 签发短期 Token

在 `websocketRequiresToken: true` 的生产部署中，建议签发短期 Token，不要把静态 Secret 嵌入客户端。

### 工作流程

1. 客户端向 `GET {tokenIssuePath}` 发送 `Authorization: Bearer {tokenIssueSecret}`，也可以使用 `X-Nanobot-Auth` Header。
2. 服务端返回一个仅能使用一次的 Token：

```json
{"token": "nbwt_aBcDeFg...", "expires_in": 300}
```

3. 客户端通过 `?token=nbwt_aBcDeFg...&client_id=...` 打开 WebSocket。
4. Token 在握手时被消耗，不能再次使用。

内置 WebUI 的 `/webui/bootstrap` 为本地或密钥认证请求返回 WebSocket 令牌和 REST `api_token`。通过 `trustedProxyAuth` 验证直接代理时，仅返回连接元数据，不签发 bootstrap 或 REST 令牌，后续握手与 REST 请求也无需令牌查询参数。

### 可信代理免 Token Bootstrap

`trustedProxyAuth` 是显式启用的替代认证方式，由身份感知反向代理先验证用户。代理断言成为整个 WebUI 的认证边界，包括 `/webui/bootstrap`、WebSocket 握手和 REST。必须同时满足直接 TCP 对端匹配 `trustedPeerCidrs`、指定断言头存在且非空；只有可信地址不够。

nanobot 只使用 `connection.remote_address` 判断对端，不使用 `X-Forwarded-For`、`Forwarded`、`X-Real-IP`、`CF-Connecting-IP` 或 `X-Forwarded-Host`。它信任已明确指定的代理提供的断言，不自行验证或解释 JWT 内容。如果不可信客户端能直接连接监听端口，不要启用此模式。

Assertion Header 必须是代理认证成功后生成的身份 Assertion，不能使用 `Host`、`Forwarded`、`X-Forwarded-*`、`X-Real-IP` 或 `CF-Connecting-IP` 等路由/客户端 Metadata Header。例如，Cloudflare Access 可转发 `Cf-Access-Jwt-Assertion`：

```json
{
  "channels": {
    "websocket": {
      "host": "127.0.0.1",
      "publicWsUrl": "wss://nanobot.example.com/",
      "trustedProxyAuth": {
        "trustedPeerCidrs": ["127.0.0.1/32", "::1/128"],
        "assertionHeader": "Cf-Access-Jwt-Assertion"
      }
    }
  }
}
```

只有直接连接的 `cloudflared` 进程通过配置的 Loopback 地址访问 nanobot，并提供非空 Assertion 时，该配置才有效。请通过防火墙隔离 nanobot；这不是基于 CIDR 的 Bootstrap 绕过方式。

### 配置示例

```json
{
  "channels": {
    "websocket": {
      "port": 8765,
      "path": "/ws",
      "tokenIssuePath": "/auth/token",
      "tokenIssueSecret": "your-secret-here",
      "tokenTtlS": 300,
      "websocketRequiresToken": true,
      "allowFrom": ["*"],
      "streaming": true
    }
  }
}
```

客户端操作流程：

```bash
# 1. Obtain a token
curl -H "Authorization: Bearer your-secret-here" http://127.0.0.1:8765/auth/token

# 2. Connect using the token
websocat "ws://127.0.0.1:8765/ws?client_id=alice&token=nbwt_aBcDeFg..."
```

### 限制

- 签发 Token 只能使用一次，每个 Token 只能完成一次握手；
- 尚未使用的 Token 最多保留 10,000 个，超过限制的签发请求会返回 HTTP 429；
- 每次签发或验证请求时，才会顺便清理已经过期的 Token。

## 一条连接承载多个聊天

一条 WebSocket 连接可以同时承载多个聊天。服务端以 `chat_id -> {connections}` 的扇出集合跟踪订阅关系，因此同一个聊天也可以镜像到多条连接，例如两个浏览器标签页。

### 典型流程（带侧边栏的 WebUI）

```text
client                                server
  | --- connect -------------------->  |
  | <-- {"event":"ready",              |
  |      "chat_id":"d3..."}   (default)|
  |                                     |
  | --- {"type":"new_chat"} --------->  |
  | <-- {"event":"attached",            |
  |      "chat_id":"a1..."}             |
  |                                     |
  | --- {"type":"message",              |
  |      "chat_id":"a1...",             |
  |      "content":"hi"} ------------>  |
  | <-- {"event":"delta", ...}          |
  | <-- {"event":"stream_end", ...}     |
  |                                     |
  | --- {"type":"attach",               |  # after page reload
  |      "chat_id":"a1..."} --------->  |
  | <-- {"event":"attached", ...}       |
```

### 规则

- 会话相关事件带有 `chat_id`；`pairing_changed`、`runtime_model_updated` 等全局通知不带此字段。先按事件类型分派，再用 `chat_id` 路由会话事件；
- `chat_id` 格式为 `^[A-Za-z0-9_:-]{1,64}$`，不符合格式的值会返回 `error`；
- 首次使用 `message` 时会自动 Attach。对于服务端在同一连接上通过 `new_chat` 生成的聊天，无需再发送单独的 `attach`；
- Envelope 无效、`type` 未知或 `chat_id` 不合法都属于非致命错误：服务端回复 `{"event":"error","detail":"..."}` 后会保持连接。

### 向后兼容

只发送纯文本或 `{"content": ...}` 的旧客户端无需修改。这些 Frame 仍会路由到当前连接的默认 `chat_id`，也就是 `ready` 中返回的 ID，不需要开启任何配置项。

### 安全边界

`chat_id` 是一种能力凭证：拥有有效 WebSocket 认证凭据并知道 ID 的调用方，可以附着到该聊天并看到输出。这适合本地单用户模型。只为 ID 加用户前缀并不能检查所有权；多用户应用必须在转发前验证访问权，需要隔离工作区、记忆和工具时使用独立实例与合适的主机权限。nanobot 不提供逐用户 WebSocket 授权。

## 安全注意事项

- **抵抗时序攻击的比较**：静态 Token 验证使用 `hmac.compare_digest`，避免时序攻击；
- **纵深防御**：HTTP 握手和消息处理两个阶段都会检查 `allowFrom`；
- **把 chat\_id 当作能力凭证**：详见[一条连接承载多个聊天](#multi-chat-multiplexing)。WebSocket 握手时的身份验证是唯一防线；通过验证的调用方可以 Attach 到它知道的任何 `chat_id`；
- **强制 TLS 版本**：启用 SSL 时，最低版本为 TLSv1.2；
- **默认安全**：`websocketRequiresToken` 默认为 `true`。只在下例限定的同机开发场景中明确设为 `false`。

## 媒体文件

出站 `message` 事件可能带有 `media` 字段，其中保存的是本地文件系统路径。远程客户端无法直接访问这些文件，需要另行提供：

- 共享文件系统挂载；或
- 一个经过身份验证、逐个检查文件访问权限的 HTTP 文件服务；不要公开暴露整个媒体目录。

## 常见配置方式

### 仅限回环地址的开发模式（不认证）

只用于同一可信机器的本地客户端，不转发端口。有意切换到此模式时，移除已有静态令牌、签发密钥和可信代理认证设置。监听所有网卡的 `0.0.0.0` 或 `::` 必须配置认证，否则会被拒绝。

```json
{
  "channels": {
    "websocket": {
      "host": "127.0.0.1",
      "port": 8765,
      "websocketRequiresToken": false,
      "allowFrom": ["*"],
      "streaming": true
    }
  }
}
```

### 静态 Token（简单身份验证）

```json
{
  "channels": {
    "websocket": {
      "token": "my-shared-secret",
      "allowFrom": ["alice", "bob"]
    }
  }
}
```

客户端使用 `?token=my-shared-secret&client_id=alice` 连接。

### 使用签发 Token 的公网 Endpoint

```json
{
  "channels": {
    "websocket": {
      "host": "0.0.0.0",
      "port": 8765,
      "path": "/ws",
      "tokenIssuePath": "/auth/token",
      "tokenIssueSecret": "production-secret",
      "websocketRequiresToken": true,
      "sslCertfile": "/etc/ssl/certs/server.pem",
      "sslKeyfile": "/etc/ssl/private/server-key.pem",
      "allowFrom": ["*"]
    }
  }
}
```

### 自定义路径

```json
{
  "channels": {
    "websocket": {
      "path": "/chat/ws",
      "allowFrom": ["*"]
    }
  }
}
```

客户端应连接 `ws://127.0.0.1:8765/chat/ws?client_id=...`，并附上配置要求的认证令牌，除非已通过可信代理认证。修改路径不会关闭认证。末尾斜杠会被规范化，因此 `/chat/ws/` 与它的效果相同。
