# 连接 Email

本指南将 nanobot 接入邮件：通过 IMAP 轮询接受的邮件，再通过 SMTP 回复。

## 完成后你会得到什么

- nanobot 专用邮箱
- `config.json` 中的 IMAP 和 SMTP 凭据
- 允许的发送者列表
- 负责轮询与回复的 Gateway

## 前置条件

- 当前 nanobot WebUI 或 CLI 已能正常回复，否则先完成[快速开始](../getting-started/quick-start.md)。
- 一个 Bot 专用邮箱。
- IMAP 和 SMTP 访问权限。Gmail 应使用应用专用密码，不要使用账户密码。

## 继续使用当前实例

已经在 WebUI 聊天时，保持页面打开并继续；它已经启动 Gateway。以后重新打开时，使用同一安装的 `nanobot webui`，不需要再次安装。

终端或服务器环境使用下方的手动配置，沿用正常工作的可执行程序、配置和实例目录。Docker 用户使用[容器命令](../advanced/deployment.md#docker-compose)。

## 启用 Email 渠道

准备专用邮箱与应用密码。在 **应用 → 聊天平台 → Email** 中授权访问邮箱，输入 IMAP/SMTP 设置，并限制允许的发送者。在 **Advanced** 中设置可信身份验证服务及其他邮箱选项。启用、保存渠道，再按提示重启。

手动配置

将下面的片段合并到 `~/.nanobot/config.json`，替换邮箱地址与密码：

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
      "autoReplyEnabled": true
    }
  }
}
```

## 应用设置

在 WebUI 中按提示重启，首次测试时保持启动器运行，不必启动另一个 Gateway。之后需要无人值守运行时，使用[后台或服务模式](../use-nanobot/cli-reference.md#gateway)。

手动修改配置后，通过所属终端、后台模式的 `nanobot gateway restart`，或系统服务、容器管理器重启已有 Gateway。没有运行中的实例时，启动 `nanobot gateway` 并保持运行。诊断命令在另一个终端执行，使用同一安装和配置。

## 测试邮件

从 `allowFrom` 中的地址向 Bot 邮箱发送邮件，并保持 Gateway 运行，等待至少一个轮询周期。

## 安全提醒

- 使用专用邮箱，不要直接接入主要个人收件箱。
- 设置 `consentGranted: false` 可完全关闭邮箱访问。
- Email 不使用私聊配对，必须收紧 `allowFrom`；`["*"]` 会接受任何人的邮件。
- 保持 SPF/DKIM 验证开启，并将 `trustedAuthservIds` 设为接收邮件服务添加的准确 `authserv-id`。Gmail 通常为 `mx.google.com`。接收服务必须在最前面添加一个合并的 `Authentication-Results` 头，并清除入站邮件中冒用相同身份的头信息。缺少该信任依据，或同一可信结果出现多次时，nanobot 会拒绝通过验证的邮件。
- 用环境变量保存邮箱密码。
- 仅在 Agent 确实需要附件时开放相应类型。

## 升级到 v0.3.5 后的邮件验证

邮件验证现在需要明确指定可信接收服务。这是一项安全相关配置变化：已有 Email 渠道只要启用了 `verifySpf` 或 `verifyDkim`，就必须设置 `trustedAuthservIds`，否则无法启动。其他渠道、邮箱凭据、已保存消息和 `allowFrom` 不需要迁移，已有值也不会被自动改写。

1. 备份配置，在设置接收服务期间暂时关闭 Email 渠道。不要通过关闭 SPF/DKIM 验证来绕过升级。
2. 向邮件服务商或管理员确认其添加的准确 `authserv-id`，并确认服务会剥离外部传入、冒用该身份的头信息。服务必须提供一个合并的 `Authentication-Results` 头。仅仅在收到的邮件中看到某个名称并不能证明它可信；不要从 IMAP 主机名推断，也不要随意复制邮件中的值。
3. 打开 **应用 → 聊天平台 → Email → Advanced**，将 **Trusted authentication services** 设为已确认的接收服务身份，保持 SPF/DKIM 验证开启。

   手动配置

   将以下字段合并到已有的 `channels.email`：

   ```json
   {
     "verifySpf": true,
     "verifyDkim": true,
     "trustedAuthservIds": ["mx.google.com"]
   }
   ```

   示例适用于使用 `mx.google.com` 的接收服务，请替换为自己确认的身份。JSON 使用列表，WebUI 接受逗号分隔的值；不接受通配符或 URL。配置多个身份表示可接受其中之一，不表示可以合并多个可信结果头。
4. 检查 IMAP/SMTP 连接，重新启用 Email；修改配置文件后重启 Gateway。从允许的地址发送普通邮件，确认可以接收与回复。连接检查成功只说明凭据和配置可用，不证明邮件服务的头信息剥离策略正确。

每个开启的验证方法都必须通过，并匹配可见发送者的域名或其父域、子域。DKIM 优先使用 `header.d`，缺少时使用接收服务报告的 `header.i` 中的域名。这不是完整的 DMARC 策略实现，域名验证也不单独验证邮箱地址的本地部分。转发服务、邮件列表，以及分别输出 SPF 和 DKIM 结果头的服务可能需要调整邮件配置。接收服务不能满足信任要求时，保持 Email 关闭。

身份验证失败的邮件仍会被跳过。检查迁移期间保持默认的 `postActionIgnoreSkipped: true`；设为 `false` 后，已配置的移动或删除操作也可能作用于被跳过的邮件。无法完成迁移时，应关闭 Email，而不是退回较弱的身份验证策略。

## 排查问题

- 登录失败：确认 IMAP/SMTP 权限与应用密码配置。
- 启动提示缺少 `trusted_authserv_ids`：完成上述升级步骤。即使已设置接收服务，每种开启的验证方法仍需要格式兼容、域名匹配的验证结果。
- 能读取但不回复：检查 `autoReplyEnabled`、SMTP 设置及允许的发送者地址。
- 附件缺失：检查 `allowedAttachmentTypes`、大小限制和 Gateway 日志。

## 下一步

- [聊天应用参考](../getting-started/chat-apps.md)
- [本地 Agent 安全](secure-local-ai-agent.md)
- [Agent 记忆](ai-agent-memory.md)
