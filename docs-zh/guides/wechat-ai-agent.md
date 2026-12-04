# 连接微信

通过 `weixin` 渠道连接微信，使用受支持的上游 API 进行二维码登录与 HTTP 长轮询。

## 完成后你会得到什么

- 已启用的 `weixin` 渠道
- 扫码登录状态
- 一个经过配对审批的微信发送者
- 负责消息投递的 Gateway

## 前置条件

- 当前 nanobot WebUI 或 CLI 已能正常回复，否则先完成[快速开始](../getting-started/quick-start.md)。
- 可以完成二维码登录的微信账户。

## 继续使用当前实例

已经在 WebUI 聊天时，保持页面打开并继续；Gateway 已在运行。以后使用同一安装的 `nanobot webui` 重新打开，不需要重复安装。

终端或服务器环境使用下方手动配置，沿用正常工作的可执行程序、配置和实例目录。Docker 用户使用[容器命令](../advanced/deployment.md#docker-compose)。

## 启用微信渠道

打开 **应用 → 聊天平台 → WeChat (Weixin)**，如有提示先安装支持，再使用微信账户完成扫码连接。启用、保存渠道并按提示重启。新的私聊发送者在获批前会收到配对码。

手动配置

安装可选渠道依赖：

```bash
nanobot plugins enable weixin
```

将以下片段合并到 `~/.nanobot/config.json`：

```json
{
  "channels": {
    "weixin": {
      "enabled": true
    }
  }
}
```

省略 `allowFrom` 会使用配对审批。新发送者第一次私聊会收到配对码，而不是直接获得 Agent 访问权。

登录：

```bash
nanobot channels login weixin
```

需要丢弃已有登录状态并重新验证时，使用 `--force`。

## 应用设置

在 WebUI 中按提示重启，首次测试时保持启动器运行，不必启动另一个 Gateway。之后需要无人值守运行时，使用[后台或服务模式](../use-nanobot/cli-reference.md#gateway)。

手动修改配置后，通过所属终端、后台模式的 `nanobot gateway restart`，或系统服务、容器管理器重启已有 Gateway。没有运行中的实例时，启动 `nanobot gateway` 并保持运行。诊断命令在另一个终端执行，使用同一安装和配置。

## 测试消息

通过微信私聊 Bot，应收到配对码。回到 WebUI 配对提示，输入自己私聊中的代码。只有匹配的待处理请求会获批，不要输入别人的代码，然后再发一次消息。

仅使用终端配对

在另一个本地终端中，使用同一实例运行：

```bash
nanobot agent -m "/pairing approve ABCD-EFGH"
```

将示例代码替换为实际配对码。

批准后再次发送消息，并在 Gateway 日志中检查发送者 ID 和回复。

## 安全提醒

- 首次设置优先配对，仅在需要静态白名单时添加 `allowFrom`。
- 已保存的登录状态代表账户访问权限，应作为敏感数据保管。
- 不要将个人账户连接到不可信工作区，也不要授予过宽的工具权限。

## 排查问题

- 登录失败：重新运行 `nanobot channels login weixin --force`。
- 首次私聊返回配对码：这是预期行为，先批准再测试正常回复。
- 消息被拒绝且没有配对码：检查日志，确认微信是否提供了回复所需的上下文 Token。
- 轮询断开：重启 Gateway，并检查上游服务的网络可达性。

## 下一步

- [聊天应用参考](../getting-started/chat-apps.md)
- [Agent 记忆](ai-agent-memory.md)
- [本地 Agent 安全](secure-local-ai-agent.md)
- [部署](../advanced/deployment.md)
