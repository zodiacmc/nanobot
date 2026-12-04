# 保护本地 AI Agent

在允许 nanobot 访问文件、执行 Shell 命令、抓取网页、连接聊天平台或接收远程用户请求前，先按本指南检查实际的权限控制。

## 完成后你会得到什么

- 限制在工作区内的 Agent 配置
- 范围明确的渠道访问权限
- 更安全的凭据保存方式
- 可选的 Linux Shell 沙箱

## 适用场景

向同事、聊天平台或公网开放 nanobot，允许广泛网页访问，或启用无人值守自动化前，都应完成这项检查。

## 开始之前

如果 nanobot 已经打开，继续使用当前 WebUI。否则先按照[新手设置](../getting-started/start-without-technical-background.md)安装、配置模型并发送一条测试消息。

## 最小可用示例

打开 **Settings → Advanced**，启用工作区限制，再选择宿主机支持的 Shell 沙箱：Linux 使用 `bwrap`，macOS 使用 `seatbelt`。Agent 不需要 Shell 时，直接关闭命令执行。如界面提示重启，完成重启后再使用。

手动配置

先启用工作区限制：

```json
{
  "tools": {
    "restrictToWorkspace": true,
    "exec": {
      "enable": true,
      "sandbox": "bwrap"
    }
  }
}
```

`bwrap` 仅支持 Linux，并需要安装 bubblewrap。macOS 使用 `"sandbox": "seatbelt"`。Windows 没有受支持的操作系统级 Shell 沙箱；应用层工作区限制不足以满足要求时，应关闭 Shell 执行。

## 长期使用建议

- 用环境变量保存模型 API Key、Bot Token 和邮箱密码。
- 不应共享记忆的数据，使用[独立实例与工作区](../advanced/multiple-instances.md)。同一实例内切换项目不会隔离记忆；互不信任的用户应使用不同操作系统账户或容器。
- 支持私聊的渠道优先使用[配对审批](../use-nanobot/configuration.md#pairing)。Slack 和 Mattermost 默认开放私聊，需要将 `dm.policy` 设为 `"allowlist"` 才会要求审批。群聊访问单独设置；仅在被提及时回复不代表只有可信用户能够调用。
- 除非明确需要远程访问，否则将 WebUI、WebSocket 和 API 绑定到 localhost。[WebUI 访问权限](../getting-started/webui.md#sharing-access)只能分享给可信管理员；它没有逐用户角色或私有话题归属。

## 安全提醒

- `restrictToWorkspace` 是应用层限制，不是操作系统沙箱。
- `tools.exec.enable: false` 会完全移除 Shell 执行能力。
- HTTP 网页抓取和 HTTP MCP 默认有 SSRF 防护，但 Shell 命令和 stdio MCP 进程不在该防护范围内。两种 Shell 沙箱都不会阻止网络访问；离线部署还需要宿主机或容器的出站网络控制。
- 在 `tools.ssrfWhitelist` 中加入过大的网段会扩大暴露范围。
- 对使用通用发送者白名单的渠道，`allowFrom: ["*"]` 会绕过配对，允许所有发送者。Slack 和 Mattermost 使用上述独立的私聊与群聊策略。

## 排查问题

- 无法读取需要的文件：确认当前工作区路径。
- 命令在 `bwrap` 下失败：检查它是否依赖沙箱外的文件。
- 本地 HTTP 工具被阻止：检查 SSRF 白名单，并仅添加确实需要的窄范围 CIDR。

## 继续阅读

- [安全配置](../use-nanobot/configuration.md#security)
- [配对审批](../use-nanobot/configuration.md#pairing)
- [部署](../advanced/deployment.md)
- [聊天应用](../getting-started/chat-apps.md)
