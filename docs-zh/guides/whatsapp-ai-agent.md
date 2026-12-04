# 连接 WhatsApp

`whatsapp` 渠道将 nanobot 关联为 WhatsApp 设备，与 CLI 和 WebUI 共用 Agent 运行时、工具、记忆和工作区。

> [!NOTE]
> WhatsApp 另有官方 Agent Platform，Agent 拥有独立聊天且只能与你对话。这是不同的渠道：不支持群聊、没有端到端加密、仅在部分国家开放，但使用官方支持的接口，不依赖关联设备。比较两者时，请阅读 [WhatsApp Agent Platform 指南](whatsapp-agent-platform.md)。

## 完成后你会得到什么

- 已安装的 WhatsApp 可选依赖
- 一个 WhatsApp 关联设备会话
- `config.json` 中已启用的 `whatsapp` 渠道
- 一个经过配对审批的发送者

## 前置条件

- 当前 nanobot WebUI 或 CLI 已能正常回复，否则先完成[快速开始](../getting-started/quick-start.md)。
- 能关联新设备的 WhatsApp 账户。
- 能持续运行 `nanobot gateway` 的机器。

## 继续使用当前实例

已经在 WebUI 聊天时，保持页面打开并继续；Gateway 已在运行。以后使用同一安装的 `nanobot webui` 重新打开，不需要重复安装。

终端或服务器环境使用下方手动配置，沿用正常工作的可执行程序、配置和实例目录。Docker 用户使用[容器命令](../advanced/deployment.md#docker-compose)。

## 启用 WhatsApp 渠道

打开 **应用 → 聊天平台 → WhatsApp**，如有提示先安装支持，再进行二维码连接。在 **WhatsApp → Settings → Linked Devices** 扫码。启用并保存渠道，首次部署在 **Advanced** 中选择仅被提及时回复群聊，再按提示重启。

手动配置

安装可选渠道依赖：

```bash
nanobot plugins enable whatsapp
```

将 WhatsApp 关联为设备：

```bash
nanobot channels login whatsapp
```

从 WhatsApp → Settings → Linked Devices 扫描二维码。

将以下片段合并到 `~/.nanobot/config.json`：

```json
{
  "channels": {
    "whatsapp": {
      "enabled": true,
      "groupPolicy": "mention"
    }
  }
}
```

省略 `allowFrom` 会对私聊启用配对审批。渠道默认 `groupPolicy: "open"`，首次部署建议明确使用更保守的 `"mention"`。

## 应用设置

在 WebUI 中按提示重启，首次测试时保持启动器运行，不必启动另一个 Gateway。之后需要无人值守运行时，使用[后台或服务模式](../use-nanobot/cli-reference.md#gateway)。

手动修改配置后，通过所属终端、后台模式的 `nanobot gateway restart`，或系统服务、容器管理器重启已有 Gateway。没有运行中的实例时，启动 `nanobot gateway` 并保持运行。诊断命令在另一个终端执行，使用同一安装和配置。

## 测试消息

在 WhatsApp 私聊 Bot，应收到配对码。回到 WebUI 配对提示，输入自己私聊中的代码。只有匹配的待处理请求会获批，不要输入别人的代码，然后再发一次消息。

仅使用终端配对

在另一个本地终端中，使用同一实例运行：

```bash
nanobot agent -m "/pairing approve ABCD-EFGH"
```

将示例代码替换为实际配对码。

审批后再发一次消息，确认私聊可以收到正常 Agent 回复。

## 安全提醒

- WhatsApp 会话数据库代表账户访问权限，应妥善保管。
- 首次设置优先配对，仅在需要静态白名单时添加 `allowFrom`。
- 将 Bot 加入群聊前，保持 `groupPolicy: "mention"`。
- 除非明确公开或已隔离，否则不要使用 `allowFrom: ["*"]`。

## 排查问题

WhatsApp 无法加载 `libmagic` 时，macOS 使用 `brew install libmagic`，Debian/Ubuntu 使用 `sudo apt install libmagic1`。Windows 请检查 `python-magic-bin` 安装及 Python 架构。

- 二维码关联失败：重新运行 `nanobot channels login whatsapp`。
- 从旧桥接程序迁移：删除 `bridgeUrl` 和 `bridgeToken`，重新登录。
- 发送者显示为 LID 而非手机号：让 nanobot 在运行时学习映射，或按完整参考配置 `lidMappings`。
- 首次私聊返回配对码：先批准再测试正常回复。

## 下一步

- [聊天应用参考](../getting-started/chat-apps.md)
- [配对审批](../use-nanobot/configuration.md#pairing)
- [本地 Agent 安全](secure-local-ai-agent.md)
- [部署](../advanced/deployment.md)
