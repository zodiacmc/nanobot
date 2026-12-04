# Day07・接入飞书（Feishu）聊天渠道

> 阶段 1.5（把同一个 Agent 接到聊天软件里）。目标：让 nanobot 通过飞书机器人收到私聊消息、完成配对批准、把 Agent 的回复发回飞书；理解 "渠道只负责收发，不碰 Agent 逻辑"。
> 上级文档：
>
> [../MCP-Agent学习总览.md](../MCP-Agent学习总览.md)
>
>  第 4.1 节 Channel。
> 官方指南（仓库内）：
>
> `docs/guides/feishu-ai-agent.md`
>
> 、
>
> `docs/chat-apps.md`
>
>  的 Feishu 段。

## 1. 今日目标与验收标准

**做完后你应该能：**



* 装并启用 `feishu` 渠道的可选依赖；

* 通过扫码或手动填 App ID / App Secret 拿到渠道凭证；

* 在 `config.json` 的 `channels.feishu` 下配置好渠道，网关重启后 `channels status` 显示 Feishu 已启用；

* 私聊机器人拿到配对码并批准，再发消息能收到 Agent 回复；

* 说清楚一条飞书消息从进来到回去，经过了哪些环节、渠道代码落在哪。

**验收清单（逐条打勾）：**



* [ ] 前置：WebUI / CLI 里 `nanobot agent -m "Hello!"` 能正常回复（Day3 已通）；

* [ ] `nanobot plugins enable feishu` 成功，依赖 `lark-oapi` 装上；

* [ ] 渠道凭证已写入 `channels.feishu`（扫码自动写，或手动填 App ID / App Secret）；

* [ ] 网关重启后 `channels status` 里 Feishu 为 ✓；

* [ ] 私聊机器人 → 收到配对码 → 已批准 → 再发消息能收到回复；

* [ ] 群里 @机器人 能触发回复（`groupPolicy: mention`）；

* [ ] 配不通的地方已记进进度日志作为卡点，不回头阻塞 MCP / Agent 主线。

> 说明：飞书自建应用需要能创建 / 审批机器人的飞书账号。如果今天没有账号或权限，把 "已完成命令行侧准备、卡在平台应用创建" 写进进度日志即可，后面随时回来补。

## 2. 前置检查

在仓库根目录 `D:\my_project\nanobot` 打开 PowerShell：



```
# 1. 模型通道先通（与渠道无关，渠道出问题前先排除模型问题）
& ".\.venv\Scripts\python.exe" -m nanobot agent -m "Hello!"

# 2. 当前渠道状态：WebSocket 已启用是正常的（WebUI 本身走它），Feishu 当前应为 ✗
& ".\.venv\Scripts\python.exe" -m nanobot channels status

# 3. 可选特性清单里 feishu 为 channel、Enabled=no
& ".\.venv\Scripts\python.exe" -m nanobot plugins list
```

预期：第 1 步能收到模型回复；第 2、3 步看到 Feishu 尚未启用。

## 3. 先懂：渠道在架构里的位置

回顾总览主线：



```
飞书消息 → FeishuChannel（渠道：收消息、发消息）→ Bus(InboundMessage)
        → AgentLoop → Runner/Provider/ToolRegistry → OutboundMessage → FeishuChannel 发回飞书
```

要点：



* **渠道不做决策、不跑工具**。它只做两件事：把平台消息转成统一的 `InboundMessage` 丢进 Bus；把 Bus 回来的 `OutboundMessage` 发回平台（含流式卡片）。

* 换一个聊天平台（Telegram / Slack / 微信…），Agent 循环、工具、记忆都不变，只换一个渠道实现。

* 飞书渠道用 **WebSocket 长连接**接收事件，所以**不需要公网 IP、不需要公网回调 URL**；网关在本地常驻即可。

## 4. 步骤 1：安装并启用渠道依赖

飞书渠道是可选插件，依赖 `lark-oapi>=1.5.0,<2.0.0`：



```
& ".\.venv\Scripts\python.exe" -m nanobot plugins enable feishu
```

这条命令会装入依赖并把渠道标记为启用（配置里 `channels.feishu.enabled` 会被写入）。之后可再查：



```
& ".\.venv\Scripts\python.exe" -m nanobot plugins list
& ".\.venv\Scripts\python.exe" -m nanobot channels status
```

> 想关掉渠道但保留已存配置：
>
> `plugins disable feishu`
>
> ；下次重启后不再加载该渠道。

## 5. 步骤 2：拿到渠道凭证

二选一。**优先方式 A（扫码登录，最快）**；账号不支持扫码再走方式 B（手动建应用）。

### 方式 A：扫码登录



```
& ".\.venv\Scripts\python.exe" -m nanobot channels login feishu
# 需要新建 / 换绑机器人时加 --force
```



* 终端打印登录 URL，或在已装 `qrcode` 包时直接显示二维码；用飞书 / Lark 手机端扫码授权。

* 授权成功后，nanobot 把 `appId`、`appSecret`、`domain`、`enabled` 写进当前配置的 `channels.feishu`。

* WebUI 里也可以走 **Channels → Feishu → Connect** 完成同样的流程；每个助手有独立配置和发件人批准记录，新增助手不会替换已有机器人。

### 方式 B：手动创建飞书机器人应用



1. 打开 [飞书开放平台](https://open.feishu.cn/app)（国际 Lark 用 `https://open.larksuite.com`），新建应用。

2. **能力**：开通 **机器人（Bot）** 能力。

3. **权限**（权限管理里勾选，改完需发布版本生效）：

* `im:message`（以机器人身份发消息）；

* `im:message.p2p_msg:readonly`（接收私聊消息）；

* 流式回复默认需要 `cardkit:card:write`（控制台常叫 "创建和更新卡片"）。若你的应用拿不到这个权限，把下面配置里 `streaming` 设为 `false`：机器人照常回消息，只是不逐字流式，改用普通卡片。

1. **事件订阅**：添加事件 `im.message.receive_v1`（接收消息），推送方式选 **长连接（Long Connection）**。

2. 在「凭证与基础信息」复制 **App ID**（形如 `cli_xxx`）和 **App Secret**。

3. **发布应用**：权限 / 事件改动后要发布新版本，否则不生效。

## 6. 步骤 3：配置字段

手动配置时，把下面片段合并进 `~/.nanobot/config.json` 的 `channels` 段（注意是合并，不要整份替换）：



```
{
  "channels": {
    "feishu": {
      "enabled": true,
      "appId": "cli_xxx",
      "appSecret": "xxx",
      "domain": "feishu",
      "groupPolicy": "mention",
      "streaming": true,
      "topicIsolation": true
    }
  }
}
```

字段对照（源码 `nanobot/channels/feishu/config.py` 的 `FeishuConfig`）：



| 字段                                 | 作用                    | 默认 / 取值                                                                                                           |
| ---------------------------------- | --------------------- | ----------------------------------------------------------------------------------------------------------------- |
| `enabled`                          | 是否加载该渠道               | `false`                                                                                                           |
| `appId` / `appSecret`              | 应用凭证（必填）              | App ID 形如 `cli_xxx` / `oapi_xxx`                                                                                  |
| `domain`                           | 站点                    | `feishu`（国内 [open.feishu.cn](https://open.feishu.cn)）；`lark`（国际 [open.larksuite.com](https://open.larksuite.com)） |
| `groupPolicy`                      | 群里触发策略                | `mention`（仅 @机器人 才回，推荐先用）；`open`（群里所有消息都回）                                                                        |
| `allowFrom`                        | 发件人静态白名单（open\_id 列表） | 省略 = 配对制（见第 8 节）；`["*"]` 放开所有人，不推荐                                                                                |
| `streaming`                        | 是否流式卡片回复              | `true`；无 `cardkit:card:write` 权限时改 `false`                                                                        |
| `topicIsolation`                   | 不同会话隔离上下文             | `true`                                                                                                            |
| `encryptKey` / `verificationToken` | 事件加密 / 校验令牌           | 长连接模式下可留空                                                                                                         |
| `reactEmoji` / `doneEmoji`         | 处理中 / 完成后回的表情         | 处理中默认 `THUMBSUP`；完成表情可选                                                                                           |
| `toolHintPrefix`                   | 流式卡片里工具提示前缀           | 默认 `🔧`                                                                                                           |
| `name`                             | 助手显示名                 | `nanobot`                                                                                                         |

> 私（私聊）聊天不受 
>
> `groupPolicy`
>
>  限制，始终会响应；群聊才按 
>
> `mention`
>
>  / 
>
> `open`
>
>  过滤。

## 7. 步骤 4：重启网关并核验



```
& ".\.venv\Scripts\python.exe" -m nanobot gateway restart
& ".\.venv\Scripts\python.exe" -m nanobot channels status
```

核验方式：



* `channels status` 里 Feishu 显示 ✓；

* 有疑问看日志：`& ".\.venv\Scripts\python.exe" -m nanobot gateway logs`，或直接读 `C:\Users\dak\.nanobot\logs\gateway.log`；

* 注意：凭证已填只代表 **Configured（已配置）**，不代表消息投递已经打通 —— 必须走到第 8 节真实收发一次才算验收。

## 8. 步骤 5：配对批准与真实收发

飞书渠道默认是**配对制**（配置里省略 `allowFrom`）：陌生用户私聊机器人，先回一个配对码，批准后才能正常用。



1. 在飞书里搜到机器人，发起私聊，发任意消息（例如 `你好`）。

2. 机器人回一条**配对码**（形如 `ABCD-EFGH`）。

3. 批准，二选一：

* WebUI：在 Channels → Feishu 的配对提示里输入这个码（只接受匹配的待处理码，别填别人的码）；

* 命令行：另开一个终端，用同一套环境和配置：



```
& ".\.venv\Scripts\python.exe" -m nanobot agent -m "/pairing approve ABCD-EFGH"
```



1. 批准后再私聊一次，例如：



```
你好，报一下现在你能用哪些工具
```

应能收到 Agent 回复；回复过程同样可在 WebUI 的「查看过程」里展开看工具调用。



1. 拉机器人进测试群，群里发：



```
@nanobot 用一句话介绍你自己
```

`groupPolicy: mention` 下，只有被 @ 才回复；没被 @ 的群消息不会触发。

> 长期使用再考虑 
>
> `allowFrom`
>
> ：把你自己的 open_id 加进去（第一次给机器人发消息时，open_id 会出现在网关日志里）。不要图省事填 
>
> `["*"]`
>
>  绕过配对。

## 9. 原理对照（回读源码）

带着这几个问题回读，不用逐行：



* 渠道插件元数据、依赖、配置字段声明在哪：`nanobot/channels/feishu/manifest.py`（`ChannelPlugin`：`runtime`、`connector`、`dependencies`、`SETUP_SPEC`）；

* 渠道抽象接口：`nanobot/channels/base.py` 的 `BaseChannel`（各渠道实现同一套 start/stop/send 契约，对接消息 Bus）；

* 飞书运行时：`nanobot/channels/feishu/runtime.py`


  * `FeishuChannel`（973 行起）：`start`（1080）/ `stop`（1177）生命周期；

  * `_on_message`（2546）：收飞书事件，转成 `InboundMessage` 进 Bus；

  * `send`（2376）/ `send_delta`（2212）：把 `OutboundMessage` 发回飞书，流式走 `send_delta`；

* 长连接：`nanobot/channels/feishu/websocket.py`；连接配置存取：`connect.py`；多助手实例：`instances.py`。

一句话结论：**渠道是 Bus 与外部平台之间的适配器**。飞书消息在 `_on_message` 处被翻译成内部消息，回复在 `send`/`send_delta` 处被翻译回飞书卡片；中间的 Agent 循环对渠道一无所知。

## 10. 卡点排查



| 现象                          | 先查什么                                                                    |
| --------------------------- | ----------------------------------------------------------------------- |
| `plugins enable feishu` 装不上 | 网络 / 代理；venv 是否在用；可先手动 `pip install "lark-oapi>=1.5.0,<2.0.0"` 再 enable |
| 渠道状态一直 ✗                    | 配置里 `enabled` 是否为 true；网关是否重启；`gateway logs` 里渠道加载报错                    |
| 私聊收不到任何消息                   | 开放平台事件 `im.message.receive_v1` 是否订阅、是否选了长连接模式；应用是否已发布新版本；当前给哪个助手发的      |
| 收到消息但机器人回不出去                | 权限 `im:message`（发消息）；日志里的飞书错误码与 request id；配对码本身走纯文本，不依赖流式卡片权限          |
| 飞书发消息毫无反应，日志里没有任何 feishu 入站 | 网关是否在运行（`gateway status`）；飞书靠本地网关维持长连接，进程没起则事件无人接收。先 `gateway --background` 常驻，再重发 |
| 入站正常、回发失败，日志报 `21001 Access denied due to platform policy` | 这是平台策略拒绝发 `app/tenant_access_token`，不是 nanobot 配置或凭证长度问题（ws 握手能成）。最常见：应用建在**个人租户**下，个人租户自建应用拿不到访问令牌，需在**企业/团队租户**里新建应用；其次是应用未发布版本、可用范围不含自己、或企业访问控制 / IP 白名单拦截。到开放平台核对所属租户、发布状态、可用范围与安全策略 |
| 流式卡片报错 / 卡住                 | 应用是否有 `cardkit:card:write`；没有就把 `streaming` 设为 `false` 再重启              |
| 只回配对码、不回正常内容                | 还没批准；回 WebUI 批准码，或 `/pairing approve <码>`                               |
| 群里 @ 也不回                    | `groupPolicy` 是否为 `mention`、是否真的 @ 到机器人；先在私聊验证通道通了再测群                   |
| 填了凭证仍不通                     | 凭证保存 ≠ 投递已通；按上面顺序从事件订阅、权限、发布版本、长连接逐项核对                                  |
| 国际版 / 国内版串站                 | `domain` 是否对应：国内 `feishu`，国际 `lark`                                     |

排查顺序：先 `nanobot agent -m "Hello!"` 确认模型通道 → 再看渠道是否加载、凭证是否写入 → 再查开放平台事件 / 权限 / 发布 → 最后看网关 `--verbose` 日志里的飞书错误码。

## 11. 安全注意



* 首次接入保持**配对制**，先不要加 `allowFrom`，更不要 `["*"]`。

* 群聊先用 `groupPolicy: mention`，确认稳定后再考虑 `open`。

* App Secret 属敏感信息：不要截图、不要提交进 git；部署到服务器时优先用环境变量注入。

* 给更多用户开放前，先复核文件、Shell、联网等工具的权限范围。

## 12. 今日笔记与下一步

在 [../进度日志.md](../进度日志.md) 追加 Day7 记录：用了哪种接入方式、渠道状态、配对与收发结果；若卡在平台应用创建或权限，单列 "卡点" 小节记录现象和待补步骤。

**下一步 Day8**：回到代码读 `agent/loop.py` 与 `agent/context.py`—— 看一条入站消息是怎么被拼成上下文、交给模型的（阶段 2 读懂原理的开端）。