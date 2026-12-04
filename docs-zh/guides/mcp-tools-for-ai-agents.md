# 为 Agent 添加 MCP 工具

nanobot 可以连接 MCP 服务，让 Agent 在内置文件、Shell、网页、定时任务、图像生成和子 Agent 工具之外使用外部能力。

## 完成后你会得到什么

- 可正常工作的 nanobot Agent
- 通过 **应用 → 工具 → MCP** 连接的服务
- 仅向模型开放所需工具的限制

## 适用场景

工具已经以 MCP 服务提供，其他应用发布了 MCP 适配器，或希望明确区分 nanobot 与外部工具逻辑时，使用 MCP。

## 开始之前

尚未安装或无法正常回复时，先完成[快速开始](../getting-started/quick-start.md)。已有正常的 WebUI 或 CLI 会话时，继续使用当前实例，不必重新安装或启动第二个 Gateway。

MCP 服务的运行环境需要单独安装，例如许多本地服务需要 `npx` 或 `uvx`。

## 最小可用示例

打开 **应用 → 工具 → MCP**，选择预设或添加自定义服务，配置命令或端点，限制启用的工具并保存。完成连接或重启提示后，在聊天中用 `@` 提及集成，并请求一个小范围测试操作。

手动配置

向 `~/.nanobot/config.json` 添加 stdio MCP 服务：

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

- 使用 `enabledTools` 只开放 Agent 实际需要的工具。
- 慢服务设置合适的 `toolTimeout`。
- 本地工具优先使用 stdio，可信远程服务使用 HTTP MCP。
- 尽可能在 nanobot 配置之外管理 MCP 服务的安装与更新步骤。

## 安全提醒

- HTTP/SSE MCP URL 使用与网页抓取相同的 SSRF 防护。
- 本地或私有 HTTP 端点需要显式配置 `tools.ssrfWhitelist`。
- stdio MCP 启动本地进程，启用前检查命令和参数。
- 可以使用环境变量或请求头时，不要在命令行参数中放密钥。

## 排查问题

- 检查运行中 Gateway 的 MCP 启动日志；重启诊断时可加 `--verbose`。
- 排查 nanobot 前，先确认 MCP 命令可以独立运行。
- HTTP MCP 服务被阻止时，检查 SSRF 白名单，并使用最小必要的主机 CIDR。

## 继续阅读

- [配置 MCP 工具](configure-mcp-tools.md)
- [MCP 配置](../use-nanobot/configuration.md#mcp-model-context-protocol)
- [安全配置](../use-nanobot/configuration.md#security)
