# 连接 QQ

本指南使用基于 botpy SDK 的 `qq` 渠道连接 QQ 开放平台机器人，目前主要支持私聊。需要 QQ 群聊和 OneBot v11 工作流时，请查看完整聊天应用参考中的 Napcat 部分。

## 完成后你会得到什么

- QQ Bot 应用
- 已启用的 `qq` 渠道
- 一个经过配对审批的 QQ 私聊发送者
- 正在运行的 Gateway

## 前置条件

- 当前 nanobot WebUI 或 CLI 已能正常回复，否则先完成[快速开始](../getting-started/quick-start.md)。
- QQ 开放平台访问权限。
- 已加入 Bot 沙箱测试成员的 QQ 账户。

## 继续使用当前实例

已经在 WebUI 聊天时，保持页面打开并继续；Gateway 已在运行。以后使用同一安装的 `nanobot webui` 重新打开，不需要重复安装。

终端或服务器环境使用下方手动配置，沿用正常工作的可执行程序、配置和实例目录。Docker 用户使用[容器命令](../advanced/deployment.md#docker-compose)。

## 启用 QQ 渠道

在 **应用 → 聊天平台 → QQ** 中使用手机 QQ 扫码。nanobot 会自动保存 AppID 和 Secret 并启用渠道；如出现安装或重启提示，按提示完成。

已有凭据时选择 **Enter credentials manually**。**Rebind bot** 可能中断其他使用同一 QQ Bot 的应用：App Secret 被重置后，旧密钥失效，其他应用也必须换用新密钥。

手动配置

安装可选渠道依赖：

```bash
nanobot plugins enable qq
```

在 QQ 开放平台创建 Bot 应用，复制 AppID 和 AppSecret，将自己的 QQ 账户加入沙箱测试成员，再把以下片段合并到 `~/.nanobot/config.json`：

```json
{
  "channels": {
    "qq": {
      "enabled": true,
      "appId": "YOUR_APP_ID",
      "secret": "YOUR_APP_SECRET",
      "msgFormat": "plain"
    }
  }
}
```

省略 `allowFrom` 会使用配对审批。新私聊发送者应先收到配对码，而不是直接获得 Agent 访问权。

## 应用设置

在 WebUI 中按提示重启，首次测试时保持启动器运行，不必启动另一个 Gateway。之后需要无人值守运行时，使用[后台或服务模式](../use-nanobot/cli-reference.md#gateway)。

手动修改配置后，通过所属终端、后台模式的 `nanobot gateway restart`，或系统服务、容器管理器重启已有 Gateway。没有运行中的实例时，启动 `nanobot gateway` 并保持运行。诊断命令在另一个终端执行，使用同一安装和配置。

## 测试消息

使用沙箱账户私聊 QQ Bot，应收到配对码。回到 WebUI 配对提示，输入自己私聊中的代码。只有匹配的待处理请求会获批，不要输入别人的代码，然后再发一次消息。

仅使用终端配对

在另一个本地终端中，使用同一实例运行：

```bash
nanobot agent -m "/pairing approve ABCD-EFGH"
```

将示例代码替换为实际配对码。

批准后再次发送消息，验证正常回复。

## 安全提醒

- 首次设置优先配对，仅在需要静态白名单时添加 `allowFrom`。
- 沙箱测试与正式发布分开处理。
- 部署服务时通过环境变量保存 AppSecret。
- 只有明确需要 QQ 账户桥接和群聊能力时才使用 Napcat。

## 排查问题

- 私聊未到达：确认发送者属于 Bot 沙箱，且 Gateway 正在运行。
- 输出格式不稳定：保持 `msgFormat: "plain"`。
- 首次私聊返回配对码：先批准再测试正常回复。
- 需要 QQ 群聊：查看完整聊天应用参考中的 Napcat 部分。

## 下一步

- [聊天应用参考](../getting-started/chat-apps.md)
- [配对审批](../use-nanobot/configuration.md#pairing)
- [Agent 记忆](ai-agent-memory.md)
- [配置 MCP 工具](configure-mcp-tools.md)
