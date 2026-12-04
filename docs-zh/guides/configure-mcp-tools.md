# 配置 MCP 工具

本指南将 MCP 服务接入 nanobot，让 Agent 通过 Model Context Protocol 使用外部工具。

## 完成后你会得到什么

- 可正常工作的 nanobot Agent
- 通过 Apps 或 `~/.nanobot/config.json` 配置的 MCP 集成
- 仅向模型开放所需工具的限制

## 适用场景

需要的能力已经有 MCP 服务，或希望在 nanobot 核心之外管理外部工具时，使用 MCP。

## 开始之前

尚未安装或无法正常回复时，先完成[快速开始](../getting-started/quick-start.md)。已有正常的 WebUI 或 CLI 会话时，继续使用当前实例，不必重新安装或启动第二个 Gateway。

先选择连接类型：nanobot 启动本地工具进程时使用 **stdio**，并自行安装 `npx`、`uvx` 等所需运行环境；已有远程 URL 时使用 **HTTP** 或 **SSE**。远程服务需要登录时，在 Apps 中配置 OAuth 并通过浏览器连接。

## 最小可用示例

本地交互设置：

1. 运行 `nanobot webui`，打开 **Apps**。
2. 选择已知 MCP 服务预设，或添加自定义 stdio、HTTP、SSE 服务。自定义 OAuth 服务在 **Authentication** 中选择 **OAuth**，保存后点击 **Connect**。Xmind、Notion、Linear 等预设可直接点击 **Connect**，在浏览器中批准访问。HTTPS 或 localhost WebUI 会自动返回；使用远程纯 HTTP WebUI 时，从浏览器地址栏复制完整 localhost 回调 URL，再粘贴到 nanobot。
3. 服务提供的工具多于任务所需时，限制启用的工具。
4. 保存并按提示重启。
5. 下一条聊天消息用 `@` 提及已连接的 MCP 服务，并请求一个小范围测试操作。

手动配置

手动或由部署系统管理配置时，将以下内容添加到 `~/.nanobot/config.json`：

```json
{
  "tools": {
    "mcpServers": {
      "filesystem": {
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/dir"],
        "enabledTools": ["read_file"]
      }
    }
  }
}
```

重启 nanobot，再提出需要该 MCP 工具的问题。

## 长期使用建议

- 优先使用 `enabledTools` 限制工具，不要默认开放全部。
- 慢操作可以设置 `toolTimeout`。
- HTTP MCP 只连接可信端点。
- 由部署系统管理的 OAuth 服务，设置 `auth: "oauth"`，再从 **应用 → 工具 → MCP** 完成浏览器连接。
- 在部署文档或脚本中固定 MCP 服务命令和版本。

## 安全提醒

- stdio MCP 会启动本地进程，启用前检查命令。
- HTTP/SSE 连接有私有及内部网络地址检查，OAuth 登录和重定向同样受此限制。
- OAuth 凭据保存在 nanobot 数据目录中，不在 `config.json` 内。
- 私有 HTTP MCP 主机仅通过窄范围 `tools.ssrfWhitelist` CIDR 放行。
- 可使用环境变量或请求头时，不要把密钥放入命令参数。

## 排查问题

- 先在 nanobot 之外确认 MCP 命令能运行。
- 检查运行中 Gateway 的工具注册日志，需要重启诊断时使用 `--verbose`；不要为同一实例启动第二个 Gateway。
- HTTP MCP URL 被阻止时，检查是否指向需要明确放行的回环或私有地址。

## 继续阅读

- [MCP 服务预设](../use-nanobot/mcp-presets.md)
- [为 Agent 添加 MCP 工具](mcp-tools-for-ai-agents.md)
- [MCP 配置](../use-nanobot/configuration.md#mcp-model-context-protocol)
- [安全配置](../use-nanobot/configuration.md#security)
