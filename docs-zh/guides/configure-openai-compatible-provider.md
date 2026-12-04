# 配置 OpenAI 兼容提供商

配置 `apiBase`、可选的 `apiKey`，再创建引用该提供商名称的模型预设，即可调用 OpenAI 兼容服务。

## 完成后你会得到什么

- 自定义模型提供商连接
- 指向该连接的模型预设
- 一次成功的 `nanobot agent` 运行

## 适用场景

适用于提供 OpenAI 兼容接口的本地或托管服务，包括内部网关、本地模型服务器，以及 nanobot 未内置的模型代理。

## 开始之前

尚未安装或无法正常回复时，先完成[快速开始](../getting-started/quick-start.md)。已有正常的 WebUI 或 CLI 会话时，继续使用当前实例，不必重新安装或启动第二个 Gateway。

排查 nanobot 前，先确认模型端点能响应：

```bash
curl -sS https://api.example.com/v1/models \
  -H "Authorization: Bearer $CUSTOM_API_KEY"
```

先替换示例 URL，并设置该端点所需的凭据环境变量。只有不要求身份验证的端点才省略请求头。成功获取模型列表只验证连通性和身份验证，不证明工具调用受支持。

## 最小可用示例

1. 打开 **Settings → Models → New preset**。
2. 在 **Provider** 中选择 **Add provider**，用自己的端点 URL 和凭据创建自定义连接。
3. 选择该端点提供的模型，为预设命名并保存。
4. 在聊天输入框中选择预设，发送 `Hello!`。

手动配置

将以下内容合并到 `~/.nanobot/config.json`：

```json
{
  "providers": {
    "custom": {
      "apiKey": "${CUSTOM_API_KEY}",
      "apiBase": "https://api.example.com/v1"
    }
  },
  "modelPresets": {
    "Custom": {
      "provider": "custom",
      "model": "provider-model-name",
      "maxTokens": 4096,
      "contextWindowTokens": 65536,
      "temperature": 0.1
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "Custom"
    }
  }
}
```

在 WebUI 中选择新预设后验证。上面的手动片段设置了全局默认模型，因此也可以在同一实例运行 `nanobot agent -m "Hello!"`。另一个 CLI 会话不会继承某个 WebUI 话题的模型选择。

## 长期使用建议

- 服务需要 `/v1` 时，在 `apiBase` 中包含该版本路径。
- 不同端点使用不同的提供商名称。
- 只有端点要求非空 Key 却不验证内容时，才使用 `EMPTY` 之类的占位值。
- 普通 Chat Completions 服务的预设 API 选择保持 Auto。
- 服务要求 Responses 或 Anthropic Messages 时，在连接的 **Advanced options** 设置支持的 API 和默认值。单个模型使用 **Settings → Models → 预设 → Advanced options → API connection** 选择 API。JSON 示例见[连接设置](../use-nanobot/configuration.md#custom-connection-apis)和[预设设置](../use-nanobot/configuration.md#preset-request-api)。

## 安全提醒

- 将提供商密钥保存在环境变量中。
- 内部模型网关应作为敏感网络服务管理。
- 处理私有工作区时，不要使用不可信代理端点。

## 排查问题

- `curl /models` 失败：先修复端点，再修改 nanobot。
- 提示未知模型：核对提供商要求的模型 ID。
- 身份验证失败：确认是否使用 Bearer 认证，以及启动 nanobot 的环境中是否存在密钥。

## 继续阅读

- [自定义提供商配置示例](../use-nanobot/provider-cookbook.md#recipe-custom-openai-compatible-provider)
- [OpenAI 兼容端点](../use-nanobot/providers-and-models.md#custom-openai-compatible-endpoint)
