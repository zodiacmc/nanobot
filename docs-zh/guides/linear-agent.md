# 将 nanobot 接入为原生 Linear 智能体

本指南从尚未配置的 Linear 渠道开始，带你完成一次可用的 @提及或 issue 委派。推荐使用 nanobot WebUI 和预填的 Linear 应用清单。请检查生成的 URL 和事件订阅，并在测试任务前确认 webhook 投递已启用。

> [!NOTE]
> Linear 的 Agent API 目前处于 Developer Preview 阶段，结构可能变化。使用此渠道时，请及时更新 nanobot。

## 渠道提供哪些能力

- 明确 @提及已安装的应用，或将 issue 委派给它，会开始新任务。
- 普通 issue 评论不会调用 nanobot。
- 在已有 Agent Session 中追加消息，会继续同一个 nanobot 会话，无需再次 @提及。
- Linear 的停止控件会请求 nanobot 取消当前轮次。与其他请求一样，发送者必须有访问权限。已投递到 Linear 的活动无法撤回。
- nanobot 通过原生 Linear Agent Activities 报告确认消息、工具活动、推理和最终回答。
- 按钮选项以 Linear 选择活动发送；要发送的本地文件会先上传到 Linear，再在回复中提供链接。
- 会话提示中的私有 `uploads.linear.app` 链接会使用工作区 OAuth 令牌下载，通过访问检查后作为入站媒体交给 nanobot。每条提示最多导入 10 个附件、总计 40 MB；跳过或不可用的文件会在提示中明确说明，不会静默失败。

OAuth 请求除 `read`、`write` 外，还包含 `app:mentionable` 和 `app:assignable`。已有工作区安装必须重新连接，才能授予 `app:assignable`。

原生渠道负责 Agent Session 的消息传输。如果智能体还需要搜索或修改 Linear issue，请连接 Linear MCP 应用。渠道上的 OAuth scope 不会自动将这些操作暴露为 nanobot 工具；MCP 也不能替代渠道的 OAuth 安装、webhook 或 Agent Session 传输。

## 开始前

这里有两个独立决定：先**连接工作区**，再**选择谁可以使用 nanobot**。管理员只需设置一次应用，队友不必各自创建应用、粘贴凭据或扫码。

```text
Prepare HTTPS → Create the Linear app → Save credentials in nanobot
             → Authorize a workspace → Enable members → Try an @mention
```

HTTPS 地址接收 Linear 事件；OAuth 将应用安装到工作区；成员访问决定谁能请求 nanobot 执行工作。三者用途不同，授权工作区不代表自动批准其中所有成员。

准备以下四项：

| 条件 | 要求 |
| --- | --- |
| 可用的 nanobot | `nanobot agent -m "Hello"` 能收到回复 |
| Linear 权限 | 有权创建私有 OAuth 应用，且工作区管理员能够批准安装 |
| 公网 HTTPS 源站 | 可访问的地址，例如 `https://nanobot.example.com`；长期使用应采用固定域名 |
| 本地路由 | 公网地址转发到 nanobot 的 Linear 监听器，默认端口为 `3979` |

公网地址填写的是**源站**，不是完整端点。应填 `https://nanobot.example.com`，不要填 `https://nanobot.example.com/linear/webhook`。

四个网络字段各有用途：

| nanobot 字段 | 使用方 | 建议值 |
| --- | --- | --- |
| **Public HTTPS URL** | Linear 通过互联网访问 | 稳定的 HTTPS 源站 |
| **Listen host** | nanobot 绑定的本地接口 | 同机代理使用 `127.0.0.1`；容器或其他主机需要访问时使用 `0.0.0.0` |
| **Listen port** | 代理或隧道转发到的本地端口 | 除非与其他服务冲突，否则保留 `3979` |
| **Webhook/OAuth paths** | 区分 webhook 投递和 OAuth 回调 | 除非代理要求不同路径，否则保留默认值 |

### Webhook 与网络要求

OAuth 连接并授权 Linear 工作区，webhook 将新的 Linear 任务送给 nanobot；此集成不会轮询任务。OAuth 返回地址和 webhook 必须到达同一个 nanobot 实例。

使用 Cloudflare Tunnel 或 Tailscale Funnel 等 HTTPS 隧道时，**不需要**公网 IP。在公网服务器上，可以通过 Caddy、nginx 或其他反向代理提供 HTTPS，并转发到 `127.0.0.1:3979`。日常使用应采用稳定域名；域名变化后，需同时更新 nanobot 的 **Public HTTPS URL** 和 Linear 应用中注册的两个 URL。

根据部署选择最简单的方案：

| 部署环境 | 建议路由 |
| --- | --- |
| 家庭服务器、笔记本或 NAT 后的网络 | 带固定域名的命名 HTTPS 隧道 |
| 已有域名和 HTTPS 代理的 VPS | 增加指向 `127.0.0.1:3979` 的反向代理路由 |
| Docker 或 Kubernetes | 将 ingress 或代理转发到容器的 `3979` 端口，公网 URL 由 ingress 提供 |
| 短期本地测试 | 可用临时 HTTPS 隧道；每次域名变化后，更新 nanobot 公网 URL 和应用的回调、webhook URL |

使用默认路径时，路由必须保留以下两个请求：

```text
https://nanobot.example.com/linear/oauth/callback  -> 127.0.0.1:3979
https://nanobot.example.com/linear/webhook         -> 127.0.0.1:3979
```

代理或隧道与 nanobot 同机运行时，将高级设置中的 **Listen host** 设为 `127.0.0.1`，避免监听器直接暴露在局域网。容器和独立反向代理主机可能需要 `0.0.0.0`。Linear 监听器在本地使用普通 HTTP；请由代理或隧道终止 HTTPS，不要把 `3979` 端口直接暴露到互联网。

只有回调和 webhook 需要公网路由。nanobot WebUI 和管理 API 应保持私有，例如放在 VPN 或 SSH 隧道之后。不要把公网域名指向 WebUI 端口。拥有 HTTPS 端点不代表任何人都能运行智能体：webhook 仍需通过签名检查，发送者仍需通过访问检查。

### 本地测试使用临时 HTTPS

安装 [cloudflared](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/downloads/)，然后在独立终端运行：

```bash
cloudflared tunnel --url http://127.0.0.1:3979
```

在后续设置中，将打印出的 `https://<random-name>.trycloudflare.com` 源站填入 **Public HTTPS URL**。授权和测试期间保持隧道运行。选择 **Connect Linear** 时才启动监听器，因此在此之前出现 502，可能只是本地监听器尚未启动。

[Quick Tunnels](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/do-more-with-tunnels/trycloudflare/) 用于测试，每次重启都会生成新域名。使用新域名继续前，请更新 nanobot 公网 URL 和 Linear 应用的 Redirect URI、Webhook URL。

以下设置必须一起更新：

| 设置 | 使用新隧道域名的值 |
| --- | --- |
| nanobot **Public HTTPS URL** | `https://<new-hostname>.trycloudflare.com` |
| Linear **Redirect URIs** | `https://<new-hostname>.trycloudflare.com/linear/oauth/callback` |
| Linear **Webhooks → URL** | `https://<new-hostname>.trycloudflare.com/linear/webhook` |

只更新 Redirect URI 会让 OAuth 成功，但任务事件仍指向旧隧道。更新 Webhook URL 后，也请检查 **Delivery status**；URL 正确不会自动启用投递。

## 推荐的 WebUI 设置流程

整个设置过程中保持 `nanobot webui` 运行。

### 1. 填写公网地址

1. 打开 **应用 → 聊天平台 → Linear**。
2. 在 **Public HTTPS URL** 中输入公网源站，例如 `https://nanobot.example.com`。
3. 暂时将三个凭据字段留空。
4. 等待 **Settings saved.**，再选择 **Create Linear app**。尚未输入地址就点击时，会显示提示并将焦点返回 URL 字段。

此时只保存部分配置是正常的，下一步才会创建凭据。

### 2. 创建 Linear 应用

1. 选择 **Create Linear app**，登录要创建应用的 Linear 工作区。
2. 检查预填表单。它应创建一个**私有**应用，并包含：

   ```text
   Redirect URI:  https://nanobot.example.com/linear/oauth/callback
   Webhook URL:   https://nanobot.example.com/linear/webhook
   Webhook types: AgentSessionEvent, PermissionChange, OAuthAuthorization
   ```
3. 如需自定义 nanobot 在 Linear 中的显示方式，选择简短易认的应用名称和图标。
4. 创建应用。
5. 在应用的 **Webhooks** 区域检查 **Delivery status**。如果是 **Disabled**，从旁边的 **…** 菜单启用。确认 URL 指向当前公网源站，且 **Events** 包含 **Agent session events**（`AgentSessionEvent`）。

> [!IMPORTANT]
> OAuth 授权和 webhook 投递是两回事。即使投递被禁用，授权也可能成功。此时 Linear 可以创建 Agent Session，但 nanobot 收不到任务，Linear 可能显示 **Agent didn't start** 或 **nanobot failed to start**。

不要订阅 `Comment` webhook。Linear 通过 `AgentSessionEvent` 投递新的 @提及和 Agent Session 后续消息；订阅评论只会增加此渠道有意忽略的事件。

### 3. 将三个凭据复制到 nanobot

在新 Linear 应用的设置中复制以下值：

| Linear 中的值 | nanobot 字段 |
| --- | --- |
| Client ID | **OAuth client ID** |
| Client Secret | **OAuth client secret** |
| Webhook signing secret | **Webhook signing secret** |

回到 **应用 → 聊天平台 → Linear**，粘贴三个值。普通字段会在短暂停顿后自动保存。每个密钥都需要单独点击旁边的 **Save**，并等待 **Saved**。必填设置保存后，**Connect Linear** 才可用。监听设置、回调路径和允许用户列表位于 **Advanced**；设置指南位于对话框的 **Help** 菜单。

掩码值旁显示 **Saved**，表示此实例已保存密钥，不是空输入。修改时选择 **Replace**，输入新密钥，再点 **Save**。**Cancel** 或 Escape 保留已有密钥不变。离开字段或显示新输入的值都不会保存。保存失败会保留草稿供重试；旧密钥不会返回浏览器。

关闭对话框会等待正在进行的保存，但不会保存尚未提交的密钥草稿。继续前请显式保存每个密钥。

像对待密码一样保护 Client Secret 和 Webhook signing secret。它们只应保存在 nanobot 配置和 Linear 应用设置中。

### 4. 授权工作区

1. 选择 **Connect Linear**。
2. 选择 **Continue in Linear**，在浏览器打开授权页面，无需扫码。
3. 选择工作区，检查应用权限和团队访问范围，由工作区管理员批准安装。
4. 返回 nanobot，等待 **Channel running** 标记。**Authorized workspaces** 会单独列出已授权工作区。

授权后 nanobot 自动启用渠道。gateway 必须保持运行，Linear 才能投递 webhook。重新打开面板即可看到运行中的渠道和已授权工作区，无需再次发起授权。工作区的 **… → Remove workspace** 可以撤销其 Linear OAuth 令牌并移除本地安装；下文说明会保留哪些数据。

预填清单为当前工作区创建私有应用。允许分发的 OAuth 应用可授权其他工作区；nanobot 会分别保存和刷新每个工作区安装。

### 5. 选择谁可以使用 nanobot

在工作区卡片下展开 **Member access**，找到自己并打开开关。对希望邀请的队友也这样操作。等待每个成员旁显示 **Saved**，他们即可使用智能体，无需配对码。

这里管理的是**工作区 → 成员**两级。Linear team 用于组织 issue，并有自己的工作流，不是需要在 nanobot 中另外配置的安装。应用只能在 Linear 已授权的团队范围内工作；成员开关不会扩大团队访问范围，也不会授予 nanobot 管理界面的访问权限。

配对码仍可作为替代方案：没有显式开关设置的成员可以先发一条提示，请管理员批准配对码，再重复提示。显式**关闭**的开关优先于配对批准；需要重新打开该开关才能恢复访问。

### 6. 测试第一个任务

1. 在已连接的 Linear 工作区打开一个 issue。
2. 添加评论，@提及应用并写明请求，例如：

   ```text
   @nanobot summarize the likely cause and suggest the next diagnostic step
   ```

   也可以将 issue 委派给应用，启动 Agent Session。
3. 打开 Agent Session。应先看到启动确认，再看到智能体活动和最终回复。
4. 在该 Agent Session 中发送后续消息，无需再次 @提及。

### 成员访问细节

列表包含应用可访问团队中的活跃真人成员，不授予额外 Linear 团队或 nanobot 管理界面权限。姓名只用于显示，权限依据限定在 OAuth 客户端和工作区内的稳定用户 ID。头像来自 Linear 的 `avatarUrl`，从 `public.linear.app` 或 `uploads.linear.app` CDN 直接加载，不发送 referrer。图片缺失、不受支持或加载失败时使用姓名首字母，无需额外关联账号。工作区 logo 来自 Linear 可选的 `Organization.logoUrl`，采用相同 CDN 限制，与工作区和成员列表独立加载；不可用时显示工作区图标。已有安装无需重新授权即可获取 logo。**Refresh members** 会更新成员目录和实际权限状态。界面在鼠标悬停或键盘聚焦时预取，将访问过的列表保存在内存中，按 gateway、管理登录、应用配置和工作区隔离。超过一分钟的列表在刷新时仍保持可见。此显示缓存不用于授权智能体请求。工作区卡片也在当前 gateway、管理登录和应用配置范围内缓存一分钟；刷新时保留已有卡片，缓慢的 logo 请求不会阻塞成员访问控件。展开 **Advanced** 可以检查 OAuth scope，授权问题仍显示在工作区卡片上。

每个开关只在服务器确认保存后改变，保存期间其他成员仍可编辑。保存失败的结果可能不确定，例如发生超时，因此再次修改该成员前请先刷新。刷新失败会保留最后一次确认的列表并显示错误，不会显示成空目录。

新成员默认关闭。已有配对批准和 **Advanced → Allowed Linear users** 仍有效，直到被成员开关明确覆盖。显式**关闭**优先于旧批准和 `*`，即使随后又批准了新的配对码也一样。请用开关重新启用该成员。如果保留 `*`，新成员仍会自动获准，界面会显示警告。要逐个批准新成员，请移除 `*`。

没有显式开关设置的成员仍可使用配对：在 WebUI 配对对话框批准待处理请求，再在同一个 Agent Session 中重复提示。也可在 **Allowed Linear users** 中保留静态 ID 列表。其他渠道的配对行为不变。

接纳请求时，nanobot 使用应用的 Linear API 授权检查当前团队成员身份，包括是否活跃，并排除应用账号。目录或 API 失败不会授权任务；瞬时失败使用渠道有界的 webhook 重试路径。这样会增加 API 请求和延迟，但不会依赖过时的缓存权限。关闭成员会阻止新请求，包括停止请求；不会取消已经接纳或执行中的任务，也不会撤回回复。管理员应单独停止进行中的任务。

默认将推理作为 Linear thought activities 发布。希望会话更简洁时，可在 **Advanced** 关闭 **Show reasoning**。当提示需要搜索、编辑或流转 issue 时，使用 **Create Linear app** 左侧的 **Configure Linear MCP** 打开 MCP 连接设置。配对和访问说明位于对话框的 **Help** 菜单。

## 连接、移除或重置工作区

每个 nanobot 实例配置一个 Linear OAuth 应用，该应用可拥有多个工作区安装。**私有**应用只能安装在自己的工作区。要让同一个应用用于其他工作区，Linear 中的分发设置必须允许该安装；更改 nanobot 字段不能绕过限制。

- **Connect workspace** 使用当前应用，打开相同的浏览器授权流程。在 Linear 中选择另一个工作区，检查团队访问范围并授权。同一个应用不需要另一套 HTTPS 地址或应用凭据。请检查新工作区的成员访问。
- 工作区上的 **… → Reauthorize** 更新连接，不创建重复安装，也不清空成员选择。可用于续期授权或授予缺失的 scope。取消授权不会影响现有连接。
- **… → Remove workspace** 撤销该工作区令牌，清除本地安装和成员开关，其他工作区不受影响。移除最后一个工作区也会停止渠道。应用凭据仍保留，以便再次连接。
- **Advanced → Reset Linear connection** 移除当前应用的所有安装，停止渠道，清除此实例的 Linear 应用设置，包括已保存凭据。需要重新开始或切换应用时使用。若某一步失败，界面会报告重置未完成；已经移除的工作区保持移除，可重试剩余步骤。

如果成员刷新或移除过程中授权发生变化，nanobot 会丢弃过时结果，不会恢复已移除的连接或覆盖新授权。请刷新工作区或成员列表，针对当前连接重试。

移除和重置都不删除 Linear 工作区、应用、issue、评论，也不删除 nanobot 对话历史或配对批准。删除应用本身是 Linear 中的独立操作。移除并重新连接工作区后，成员开关从头设置，但保留的配对批准或 `allowFrom` 条目仍可能授予访问。**重置不等于清除全部授权历史。**

## 更新远程安装

成员管理同时涉及 Python 渠道代码和 WebUI 资源。本地分支不会更新已经运行的远程 gateway；安装本地客户端也不会替换远程 gateway 提供的浏览器界面。

1. 在独立 checkout 中使用测试配置和状态开发、验证。不要将生产 OAuth 令牌、模型密钥或配对状态复制到开发配置，也不要让第二个 gateway 连接同一个生产 webhook 安装。
2. 审查和部署获得批准后，一致地备份远程配置、配对文件和 Linear SQLite 状态。停止 gateway 或使用 SQLite 备份；WAL 仍在写入时只复制数据库文件是不够的。
3. 将远程源码和依赖更新到已审查版本，从同一版本构建 WebUI，再重启 gateway。保留远程凭据和状态；已有 OAuth scope 和 webhook 路由无需更改。
4. 验证成员列表、现有所有者访问、启用和禁用行为，并确认管理界面仍保持私有。只有明确决定后才授予队友访问权限。

成员开关保存在实例的 `linear/state.sqlite3`，与旧配对和配置分开。旧代码会忽略这些覆盖规则：**用开关撤销访问后，不要盲目回滚**，否则旧代码可能通过保留的配对批准或通配符重新启用成员。回滚期间保持渠道关闭，直到旧版允许列表和配对配置已核对修正。普通重启和重新连接同一 OAuth 应用会保留成员选择。

## 验证设置

以下检查全部通过后，设置才算完成：

- **应用 → 聊天平台 → Linear** 显示渠道已开启，无运行错误。
- Linear 应用的 **Webhooks → Delivery status** 已启用，URL 使用当前公网源站，**Events** 包含 **Agent session events**。
- 渠道运行时，在 nanobot 所在机器打开 `http://127.0.0.1:3979/linear/health` 返回 `{"ok":true}`。修改过监听地址或端口时，请使用实际配置。
- 如果代理也转发 `/linear/health`，其公网 URL 返回 `{"ok":true}`。这项是可选的：只公开回调和 webhook 的代理，对公网 health 返回 404 可以是正常情况。用成功的 OAuth 和 webhook 投递验证这两条路由，不要为此公开管理界面。
- 新评论明确 @提及后，创建 Agent Session 并收到回复。
- 将 issue 委派给应用后，创建 Agent Session 并收到回复。
- 没有 @提及的普通 issue 评论不触发任务。
- 在 Agent Session 内追加消息，无需再次 @提及也能收到回复。

## 手动配置

手动配置

部署工具直接管理 `~/.nanobot/config.json` 时可采用此方式。上面的 WebUI 方式更简单，因为它会生成 Linear 应用定义，并协助完成 OAuth。

将以下片段合并到 `~/.nanobot/config.json`：

```json
{
  "channels": {
    "linear": {
      "enabled": true,
      "clientId": "YOUR_LINEAR_CLIENT_ID",
      "clientSecret": "YOUR_LINEAR_CLIENT_SECRET",
      "webhookSigningSecret": "YOUR_LINEAR_WEBHOOK_SIGNING_SECRET",
      "publicBaseUrl": "https://nanobot.example.com",
      "host": "127.0.0.1",
      "port": 3979,
      "webhookPath": "/linear/webhook",
      "oauthCallbackPath": "/linear/oauth/callback",
      "allowFrom": ["YOUR_LINEAR_USER_ID"],
      "showReasoning": true
    }
  }
}
```

在 Linear OAuth 应用中注册以下精确 URL：

```text
OAuth callback: https://nanobot.example.com/linear/oauth/callback
Webhook:        https://nanobot.example.com/linear/webhook
```

webhook 只订阅 `AgentSessionEvent`、`PermissionChange` 和 `OAuthAuthorization`，并在 Linear 应用设置中启用投递。不要订阅 `Comment`。仍须完成 WebUI 中的 OAuth 连接步骤，以安装应用并保存工作区级访问令牌和刷新令牌。

## 安全与可靠性

- OAuth 使用授权码流程、PKCE、短期 CSRF state 和 Linear 应用身份。
- 在解析 JSON 之前，使用原始请求体和 `Linear-Signature` 验证 webhook；还会检查投递时间戳及配置的 OAuth Client ID。
- 通过 `Linear-Delivery` ID 去重。
- 已验证事件先提交到本地 SQLite 队列，再返回 HTTP 200。重启后会重试已入队但尚未分发的 webhook 投递，但这不保证恢复中断的智能体轮次。
- 访问令牌和轮换的刷新令牌保存在 Linear 渠道状态数据库，不放在 `config.json` 或浏览器中。
- 撤销 OAuth 后，本地会移除受影响的工作区安装。

备份 nanobot 实例数据目录时，应像保护其他凭据一样谨慎。不要公开 `linear/state.sqlite3`、Client Secret 或 Webhook signing secret。

## 故障排查

| 现象 | 检查方式 |
| --- | --- |
| **Create Linear app** 要求公网地址或等待保存 | 在 **Public HTTPS URL** 中只填写公网 HTTPS 源站，等待自动保存完成。保存失败时修正地址或点击 **Retry**。 |
| Linear 拒绝回调或 webhook URL | 使用公网 `https://` 域名。**Public HTTPS URL** 不接受 HTTP、localhost、私网 IP 或带路径的地址。 |
| `Invalid redirect_uri parameter for the application` | 找到与 nanobot Client ID 对应的 Linear 应用，将 **Redirect URIs** 设为当前公网源站加 `/linear/oauth/callback`，或实际配置的 OAuth 路径。它必须匹配授权请求的 `redirect_uri`。保存后取消 nanobot 中待处理的授权，再次开始 **Connect Linear**。 |
| 隧道 URL 变化 | 同时更新 nanobot 的 **Public HTTPS URL**、Linear 应用的 Redirect URI 和 Webhook URL，再次开始 **Connect Linear**。 |
| 公网 health 返回 502 | 开始 **Connect Linear** 或启用已连接的渠道。先检查本地 health，再确认隧道或代理指向同一个监听端口。 |
| OAuth 能打开但无法完成 | 保持 `nanobot webui` 运行，确认代理将 `/linear/oauth/callback` 转发到配置的监听地址和端口，再次开始 **Connect Linear**。 |
| Linear 中 OAuth 完成，nanobot 仍等待 | 保持 nanobot 连接对话框打开。确认 Redirect URI 到达同一个 nanobot 进程，查看 gateway 日志中的回调或令牌交换错误。 |
| 密钥显示 **Saved**，但看不到明文 | 属于预期行为。密钥保存在此实例，不返回浏览器。只有要修改时才使用 **Replace → Save**。 |
| 授权时无法选择另一个工作区 | 检查当前应用的分发设置及你在 Linear 中的安装权限。私有应用只用于自己的工作区；**Connect workspace** 不会创建新应用。 |
| 本地 health URL 无法加载 | 开始 **Connect Linear** 或启用已连接的渠道，再检查监听地址和端口。 |
| **Agent didn't start**、**nanobot failed to start**，或会话停在 **Thinking…** 不回复 | 先检查 Linear 应用的 **Webhooks → Delivery status**。若为 **Disabled**，从 **…** 启用。确认当前 Webhook URL 和 `AgentSessionEvent` 订阅，再在 Linear 会话选择 **Retry**。OAuth 成功和 `/linear/health` 正常不代表 Linear 正在发送事件。 |
| 投递启用后，@提及仍不回复 | 检查 Linear 应用的 **Webhook delivery failures**，运行 `nanobot gateway logs`。404 指向 webhook 路径问题，502 指向监听器或隧道问题，401 可能是签名密钥不匹配或事件时间戳过期。确认 Client ID 和签名密钥属于同一应用，工作区授权未被撤销。 |
| 第一次 @提及返回配对码 | 在工作区的 **Member access** 启用成员，或在 WebUI 配对对话框批准代码，再重复提示。显式关闭的成员必须在 **Member access** 中修改；配对或允许列表变化不能覆盖关闭状态。 |
| 普通评论没有反应 | 属于预期行为。通过 @提及应用开始任务，或在已有 Agent Session 中继续。 |
| 委派 issue 没有开始会话 | 重新连接工作区，授予 `app:assignable`，再确认应用可以被选为 issue 的委派对象。 |
| 智能体能讨论 issue，却不能搜索或修改 | 从 **Configure Linear MCP** 连接 Linear MCP 应用。原生渠道只传输对话，不添加 issue 管理工具。 |
| 授权报告缺少 scope | 从 nanobot 重新连接，不要复用遗漏 `read`、`write`、`app:mentionable` 或 `app:assignable` 的授权 URL。 |

Linear 平台侧行为请参考官方 [Agents 指南](https://linear.app/developers/agents)、[OAuth 应用清单参考](https://linear.app/developers/oauth-app-manifests)、[OAuth 指南](https://linear.app/developers/oauth-2-0-authentication)和 [webhook 参考](https://linear.app/developers/webhooks)。
