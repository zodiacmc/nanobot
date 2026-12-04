# 配置网页搜索

nanobot 内置网页搜索与抓取工具。搜索默认使用 DuckDuckGo，也可以连接需要 API 的服务或自托管提供商。

## 完成后你会得到什么

- 已启用的网页工具
- 在 WebUI 或 `config.json` 中选定的搜索提供商
- 按需设置的网页内容抓取方式

## 适用场景

Agent 需要最新信息、公开网页研究、寻找资料来源或在任务中读取页面时，配置网页搜索。

## 开始之前

尚未安装或无法正常回复时，先完成[快速开始](../getting-started/quick-start.md)。已有正常的 WebUI 或 CLI 会话时，继续使用当前实例，不必重新安装或启动第二个 Gateway。

网页工具默认启用。只有需要指定提供商、API Key、代理、抓取方式或 SSRF 白名单时才需要额外配置。

## 最小可用示例

本地交互设置：

1. 运行 `nanobot webui`。
2. 打开 **Settings → Capabilities → Web access**。
3. 启用网页搜索，选择提供商，并按需输入 API Key。
4. 保存，如有提示则重启。
5. 提出需要最新信息的问题，并检查引用来源。

手动配置

手动或由部署系统管理配置时，可以使用默认搜索提供商：

```json
{
  "tools": {
    "web": {
      "enable": true,
      "search": {
        "provider": "duckduckgo"
      }
    }
  }
}
```

也可以使用 API 提供商：

```json
{
  "tools": {
    "web": {
      "search": {
        "provider": "brave",
        "apiKey": "${BRAVE_API_KEY}"
      }
    }
  }
}
```

提出需要最新信息的问题，在 WebUI 或日志中检查工具活动。

## 长期使用建议

- 将 API Key 保存在环境变量中。
- 使用 `maxResults` 调整每次查询的结果数量。
- 将 `network.proxy` 设为可信代理，再启用 `tools.web.useProxy`。WebUI 中先配置 **Settings → Advanced → Shared proxy**，再为网页访问打开 **Use proxy**。
- 需要在本地转换页面时，设置 `fetch.useJinaReader: false`。

## 安全提醒

- 网页抓取与 HTTP MCP 共用地址检查，默认阻止私有网络、回环、链路本地地址和云元数据地址。
- `useJinaReader` 默认开启，会将抓取的 URL 交给远程阅读服务。带用户凭据或 Token、签名查询参数的 URL 会改为本地抓取，但无法识别嵌在路径中的密钥；URL 必须留在本地时，关闭远程阅读服务。
- `tools.ssrfWhitelist` 只添加可信的窄范围 CIDR。它会让对应网段绕过私有地址限制，因此范围越小越好。
- 未检查权限前，不要向公共聊天用户开放不受限制的网页和 Shell 访问。

## 排查问题

- 搜索无结果：更换提供商或检查 API Key。
- 抓取被阻止：检查目标 URL 和 SSRF 白名单。
- 代理导致网络行为变化：核对 `NO_PROXY` 和代理设置。

## 继续阅读

- [网页工具配置](../use-nanobot/configuration.md#web-tools)
- [安全配置](../use-nanobot/configuration.md#security)
- [WebUI](../getting-started/webui.md)
