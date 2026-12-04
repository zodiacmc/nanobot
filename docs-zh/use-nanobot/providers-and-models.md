# Provider 与模型

第一次回复因为 Provider 或模型不匹配而失败，或者你想把示例配置改成另一家 Provider 时，请从本页开始。如果已经确定要用哪一家，只想复制一份可直接修改的配置，请打开 [Provider 配置配方](provider-cookbook.md)。

普通设置请打开 WebUI 的**设置 → 模型 → 新建预设**，选择 Provider；需要新连接时，在 **Provider** 菜单中选择**添加 Provider**。操作步骤见[配置模型](../getting-started/quick-start.md#2-configure-your-model)。本地地址和连接专用字段也在该编辑器填写，需要时展开**高级选项**。下面的 JSON 适用于无界面部署、配置文件管理和诊断。

OpenAI Codex、xAI Grok 和 GitHub Copilot 的模型选择器会读取在线目录。服务明确拒绝授权时，选择器隐藏搜索和模型列表，并提供**重新登录**。从 WebUI 成功登录后，会清除目录缓存并恢复模型选择；已有预设、选中的模型和未保存的预设内容不会丢失。网络故障、限流或服务暂时不可用时，会保留缓存或内置目录并提示数据可能过时，可以重试刷新，也可以手动填写模型 ID。

聊天成功不一定说明当前 Provider 的授权仍有效，因为可能使用了备用模型。发生切换时，输入框上方会显示可关闭的提示，说明实际使用的模型并链接到模型设置。如果 Provider 明确拒绝 OAuth 凭据，提示会优先说明需要重新登录的 Provider，再说明备用模型已完成回复。网络故障、普通权限拒绝和限流不会要求重新登录，也不会改变所选预设。

无论使用哪种接入方式，都先回答三个问题：

1. 这份凭据或 Endpoint 属于哪一家 Provider？
2. 该 Provider 要求使用什么格式的模型名称？
3. 它需要 `apiKey`、`apiBase`、OAuth 登录、云平台凭据，还是只需要一个本地服务 URL？

建议在**设置 → 模型**创建具名预设，再在聊天输入框中选择。旧配置中的 `agents.defaults.provider` 和 `agents.defaults.model` 仍然有效，但预设能让运行时 `/model` 切换和备用模型链更清楚。初次设置时，请在预设中明确指定 `provider`；确认正常后，需要时再改回 `"auto"`。

## 不靠猜测选择 Provider

文档写出具体 Provider 名称，是为了让 JSON 可以复制，并不表示 nanobot 对 Provider 做了排名。请从你实际拥有或控制的服务与 Endpoint 出发：

| 你手里有什么 | 应该怎样配置 |
| --- | --- |
| 托管 Provider 或网关提供的 API Key | 设置对应的 `providers.<name>.apiKey`，再创建一个使用该 Provider 名称和服务方模型 ID 的 Preset。 |
| OpenCode Zen 或 Go Key | 设置 `providers.opencodeZen.apiKey` 或 `providers.opencodeGo.apiKey`，然后在 Preset 中使用 `provider: "opencode_zen"` 或 `provider: "opencode_go"`。 |
| 公司代理或区域 Endpoint | 使用对应 Provider 配置块；代理给出了 URL 时再设置 `apiBase`。 |
| 本地 OpenAI 兼容服务 | 使用 `ollama`、`vllm`、`lmStudio` 或 `custom` 等本地 Provider 配置块，通常还要填写 `apiBase`。 |
| 通过 OAuth 登录的账户 | 在**设置 → 模型**选择 Provider 并完成登录，再在预设中明确选择该 Provider。 |
| 还没有 Provider | API 账户示例见[准备模型信息](../getting-started/start-without-technical-background.md#2-prepare-your-model-details)，本地模型见 [Ollama 配方](provider-cookbook.md#recipe-ollama-local-model)。选择前确认账户权限、费用、地区可用性和隐私要求。 |

## 最小配置结构

```json
{
  "providers": {
    "openrouter": {
      "apiKey": "sk-or-v1-xxx"
    }
  },
  "modelPresets": {
    "primary": {
      "provider": "openrouter",
      "model": "anthropic/claude-opus-4.5",
      "maxTokens": 8192,
      "contextWindowTokens": 65536,
      "temperature": 0.1
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "primary"
    }
  }
}
```

Provider 配置负责告诉 nanobot 凭据和 Endpoint；模型 Preset 负责把 Provider 与模型配成一组；Agent 默认设置决定普通 Turn 使用哪一个具名 Preset。替换示例时，请把 Provider 和模型一起换掉。拿一家 Provider 的 API Key 配另一家服务的模型 ID，是首次运行最常见的失败原因。

## Provider、模型、API Key 与基础 URL

这几个字段回答的是不同问题：

| 字段 | 所在位置 | 含义 |
| --- | --- | --- |
| `provider` | `modelPresets.<name>.provider` | 由哪一个 nanobot Provider Adapter 发送请求。 |
| `model` | `modelPresets.<name>.model` | 该 Provider 或网关要求的模型 ID。 |
| `apiKey` | `providers.<provider>.apiKey` | Provider 凭据。Secret 请使用 `${ENV_VAR}`。 |
| `apiBase` | `providers.<provider>.apiBase` | Provider Endpoint 的 HTTP 基础 URL。 |
| `useProxy` | `providers.<provider>.useProxy` | 让此 Provider 使用共享的 `network.proxy`。支持 OpenAI 兼容连接、Anthropic Messages、OpenAI Codex 和 xAI OAuth。 |

OpenRouter、Anthropic 直连、OpenAI 直连、Groq、Bedrock 等内置托管 Provider 通常不需要填写 `apiBase`，因为 nanobot 已经知道它们的默认 Endpoint。`custom`、本地 OpenAI 兼容服务、Provider 代理、区域 Endpoint 或订阅 Endpoint 则需要设置。如果 Endpoint 要求 API 版本路径，请把它也包含在内，例如 `https://api.example.com/v1` 或 `http://localhost:11434/v1`。

在**设置 → 高级 → 共享代理**填写 `network.proxy`，再为需要代理的连接启用 `useProxy`。支持 `openai`、`custom`、具名自定义 Provider、OpenRouter 类网关、本地 OpenAI 兼容服务、Anthropic Messages、`openai_codex` 和 `xai_grok`；OAuth 连接的 Token 交换和刷新也会使用它。`bedrock`、`azure_openai`、`github_copilot` 不支持此开关，应使用各自的连接设置。关闭 `useProxy` 会保留通常的环境或系统代理行为。迁移旧地址前请阅读[共享代理配置](configuration.md#shared-network-proxy)。

工具执行需要 API 返回结构化工具调用字段。若回复出现 `<tool_call>`、`<function=...>` 或 `<parameter=...>` 标记，自托管模型应配置对应的工具调用解析器；托管服务应返回结构化 `tool_calls`，否则改用兼容的模型和端点。nanobot 将这些标记保留为文本，不会执行代码示例。切换渠道或隐藏标记不能修复服务商格式问题。

## 内联图片请求

发送较大的内联图片批次前，Provider 会准备较小的传输副本，不修改原始附件。此处理适用于 Responses、Chat Completions、Anthropic Messages 和 Bedrock Converse，也包括工具返回的图片及 Responses 历史重放中的图片。先按原尺寸重新编码，仍有需要时再将每个维度最多缩小 25%，JPEG 质量不低于 65；PNG 保留透明度。图片 data URL 的共享 1 MB 预算是尽力达到的传输目标，不是硬性保证。小图片块、动图和远程引用保留原始载荷；网关日志记录尺寸与字节数。

允许 Responses 兼容回退时，切换到 Chat Completions 仍会保留图片。自动重试也保留原图。供应商拒绝请求时，请检查模型预设或换用兼容模型；nanobot 不会悄悄删图再试。

## 常见 Provider 配置

### OpenRouter 网关

下面的配置适合由 OpenRouter 提供的模型 ID：

```json
{
  "providers": {
    "openrouter": {
      "apiKey": "${OPENROUTER_API_KEY}"
    }
  },
  "modelPresets": {
    "primary": {
      "provider": "openrouter",
      "model": "anthropic/claude-opus-4.5",
      "maxTokens": 8192,
      "contextWindowTokens": 65536
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "primary"
    }
  }
}
```

模型 ID 必须与 OpenRouter 列出的内容完全一致。

要启用 OpenRouter 服务器托管的搜索与抓取，请添加：

```json
{
  "providers": {
    "openrouter": {
      "extraBody": {
        "tools": [
          { "type": "openrouter:web_search" },
          { "type": "openrouter:web_fetch" }
        ]
      }
    }
  }
}
```

上述与 Chat Completions 兼容的 OpenRouter [服务器工具](https://openrouter.ai/docs/guides/features/server-tools)会追加在 nanobot 生成的函数之后，因此同一次请求仍可使用 `write_file` 等无关本地工具。仅支持 Responses 的服务器工具要求 OpenRouter Provider 当前尚未启用的 API Surface。

### OrcaRouter Gateway

[OrcaRouter](https://www.orcarouter.ai) 是 OpenAI 兼容的模型路由网关。配置内置 `orcarouter` Provider，并使用 OrcaRouter 目录中的模型 ID：

```json
{
  "providers": {
    "orcarouter": {
      "apiKey": "${ORCAROUTER_API_KEY}"
    }
  },
  "modelPresets": {
    "primary": {
      "provider": "orcarouter",
      "model": "orcarouter/auto",
      "maxTokens": 8192,
      "contextWindowTokens": 65536
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "primary"
    }
  }
}
```

请严格使用 OrcaRouter 列出的模型 ID。`orcarouter/auto` 会自动选择合适的上游，也可以使用 `anthropic/claude-sonnet-4.6` 或 `openai/gpt-5` 等显式 ID。OrcaRouter API Key 以 `sk-orca-` 开头；在 **Settings → Models** 保存 Key 后，WebUI 可以加载该账号的模型目录。

### Eden AI Gateway

Eden AI 在 `https://api.edenai.run/v3` 提供 OpenAI 兼容的 Chat Completions Endpoint。配置内置 `edenai` Provider，并使用 Eden AI 列出的完整 `provider/model` 标识：

```json
{
  "providers": {
    "edenai": {
      "apiKey": "${EDENAI_API_KEY}"
    }
  },
  "modelPresets": {
    "primary": {
      "provider": "edenai",
      "model": "anthropic/claude-sonnet-4-5",
      "maxTokens": 8192
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "primary"
    }
  }
}
```

nanobot 会原样发送包含 Provider 前缀的模型 ID。请从 Eden AI 的[模型列表](https://www.edenai.co/docs/v3/llms/listing-models)选择当前可用模型；在 **Settings → Models** 保存 Eden AI API Key 后，WebUI 也可以加载该目录。

### OpenCode Zen 与 Go

OpenCode Zen 和 OpenCode Go 是由 OpenCode 管理、面向编码 Agent 模型的网关。两者共用 `OPENCODE_API_KEY`，但在 nanobot 中使用不同的 Provider 配置 Key 和默认基础 URL。

```json
{
  "providers": {
    "opencodeZen": {
      "apiKey": "${OPENCODE_API_KEY}"
    }
  },
  "modelPresets": {
    "primary": {
      "provider": "opencode_zen",
      "model": "opencode/deepseek-v4-pro",
      "maxTokens": 8192,
      "contextWindowTokens": 65536
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "primary"
    }
  }
}
```

使用 OpenCode Go 时，请替换 Provider 配置块和 Preset：

```json
{
  "providers": {
    "opencodeGo": {
      "apiKey": "${OPENCODE_API_KEY}"
    }
  },
  "modelPresets": {
    "primary": {
      "provider": "opencode_go",
      "model": "opencode-go/deepseek-v4-flash",
      "maxTokens": 8192,
      "contextWindowTokens": 65536
    }
  }
}
```

OpenCode 的 Zen 模型使用 `opencode/<model-id>`，Go 使用 `opencode-go/<model-id>`。nanobot 接受这些前缀，发送前会移除。请选择对应 Zen 或 Go 服务通过 Chat Completions 或 Responses 提供的模型；这些连接不支持要求 Anthropic Messages 或其他专用 API 的模型。

OpenCode Go 的 `muse-spark-1.2-contributor` 和 `muse-spark-1.3-contributor` 保持 API 选择为 **Auto** 即会自动使用 Responses。其他模型默认使用 Chat Completions。如果其他模型要求 Responses，只有服务明确支持时才在预设的**高级选项**中选择。详见[预设 API 设置](configuration.md#preset-request-api)。

### Anthropic 直连

```json
{
  "providers": {
    "anthropic": {
      "apiKey": "${ANTHROPIC_API_KEY}"
    }
  },
  "modelPresets": {
    "primary": {
      "provider": "anthropic",
      "model": "claude-opus-4-5",
      "maxTokens": 8192,
      "contextWindowTokens": 200000
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "primary"
    }
  }
}
```

Anthropic 直连使用原生 Anthropic Provider。Provider 是 Anthropic 时，不要填 OpenRouter 的模型 ID。

使用 Anthropic 兼容代理时，Provider 仍保持 `anthropic`，只覆盖 `apiBase`：

```json
{
  "providers": {
    "anthropic": {
      "apiKey": "${ANTHROPIC_API_KEY}",
      "apiBase": "https://anthropic-proxy.example.com"
    }
  },
  "modelPresets": {
    "primary": {
      "provider": "anthropic",
      "model": "claude-sonnet-4-5"
    }
  }
}
```

具名自定义 Provider 也可以使用 Anthropic Messages：将 `providers.<name>.api.supportedApis` 设为 `["anthropic_messages"]`。Auto 预设会使用该连接的凭据和地址发送 Messages 请求。

### OpenAI 直连

```json
{
  "providers": {
    "openai": {
      "apiKey": "${OPENAI_API_KEY}"
    }
  },
  "modelPresets": {
    "primary": {
      "provider": "openai",
      "model": "gpt-5",
      "maxTokens": 8192,
      "contextWindowTokens": 128000
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "primary"
    }
  }
}
```

请把模型换成账户实际可用的 ID。API 选择通常保持 Auto；需要指定 Chat Completions 或 Responses 时，在预设的**高级选项**中选择，详见[预设 API 设置](configuration.md#preset-request-api)。`providers.openai.api` 指定连接默认值，显式预设会覆盖它。旧配置仍有 `apiType` 时，请按照[迁移说明](configuration.md#legacy-openai-api-selector-migration)处理。

### DeepSeek

在**设置 → 模型**选择 **DeepSeek**。`deepseek-flash` 支持文字和图片输入，`deepseek-v4-pro` 只支持文字。官方服务也接受 `deepseek-v4-flash` 和 `deepseek-v4-flash-vision-exp` 作为 Flash 别名；可用性以[官方模型说明](https://api-docs.deepseek.com/quick_start/pricing)为准。

已知的 Flash 与 Pro 模型提供 `none`、`low`、`high`、`max` 推理设置。不填时遵循 Provider 默认值，目前为启用思考且使用 `high`；选择 `none` 可关闭思考。输出预算同时包含推理与最终回答。

在官方地址 `https://api.deepseek.com`（可带 `/v1`）上，这些模型的 **Auto** 选择使用 Responses。代理地址应使用代理文档中的模型 ID：`deepseek-flash` 在其他地址默认用 Chat Completions，上述 V4 名称默认用 Responses。仅当代理支持时才为 `deepseek-flash` 显式选择 Responses，详见[预设 API 设置](configuration.md#preset-request-api)。

需要联网搜索时，请配置 nanobot 的[网页搜索工具](../guides/configure-web-search.md)。选择 DeepSeek 模型不会自动启用 DeepSeek 托管搜索。

### 自定义 OpenAI 兼容 Endpoint

如果一个 OpenAI 兼容 Endpoint 没有对应的具名 Provider，可以使用 `custom`：

```json
{
  "providers": {
    "custom": {
      "apiKey": "${CUSTOM_API_KEY}",
      "apiBase": "https://example.com/v1"
    }
  },
  "modelPresets": {
    "primary": {
      "provider": "custom",
      "model": "provider-model-name",
      "maxTokens": 8192,
      "contextWindowTokens": 65536
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "primary"
    }
  }
}
```

`custom` 无法推断默认基础 URL，因此必须设置 `apiBase`。

如果有多个自定义 OpenAI 兼容 Endpoint，请在 `providers` 下为每个 Endpoint 分配独立的 Provider Key，并在模型 Preset 中使用同一个 Key。名称可以按你的环境来定，例如 `companyProxy`、`tenant-a` 或 `dev-local`。

```json
{
  "providers": {
    "companyProxy": {
      "apiKey": "${COMPANY_PROXY_API_KEY}",
      "apiBase": "https://llm-proxy.example.com/v1"
    },
    "tenant-a": {
      "apiBase": "https://tenant-a.example.com/v1"
    }
  },
  "modelPresets": {
    "company": {
      "provider": "companyProxy",
      "model": "gpt-4o-mini",
      "maxTokens": 8192,
      "contextWindowTokens": 65536
    },
    "tenantA": {
      "provider": "tenant-a",
      "model": "served-model-name",
      "maxTokens": 8192,
      "contextWindowTokens": 65536
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "company"
    }
  }
}
```

自定义 Provider Key 定义直连连接；未声明 API 时默认使用 OpenAI 兼容的 Chat Completions。`apiBase` 必填，因为 nanobot 无法推断地址；本地服务或无需鉴权的私有代理可以不填 `apiKey`。名称不能与 `openai`、`openai-codex`、`github-copilot`、`lm-studio` 等内置名称或别名冲突。支持的协议通过 `api` 声明，详见[连接请求 API](configuration.md#custom-connection-apis)。

如果自定义 Endpoint 文档提供了非标准的思考开关，可以把 `providers.<name>.thinkingStyle` 设为 `thinking_type`、`enable_thinking` 或 `reasoning_split`。nanobot 会把 `reasoningEffort` 映射到该 Provider 的专用请求 Body。普通 OpenAI 兼容 Endpoint 请留空。

### ModelScope

ModelScope（魔搭社区）提供 OpenAI 兼容的 LLM Endpoint，以及独立的异步图像生成 API；内置 `modelscope` Provider 同时支持两者。

创建 ModelScope [Access Token](https://modelscope.cn/my/myaccesstoken)，再选择模型页面上支持 API-Inference 的模型。下例使用 [`Qwen/Qwen3-32B`](https://modelscope.cn/models/Qwen/Qwen3-32B)；托管可用性和配额由 ModelScope 决定，最新服务信息请看官方 [API-Inference 指南](https://modelscope.cn/docs/model-service/API-Inference/intro)。

```json
{
  "providers": {
    "modelscope": {
      "apiKey": "${MODELSCOPE_API_KEY}"
    }
  },
  "modelPresets": {
    "primary": {
      "provider": "modelscope",
      "model": "Qwen/Qwen3-32B",
      "maxTokens": 8192,
      "contextWindowTokens": 65536
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "primary"
    }
  }
}
```

请完整使用 ModelScope 发布的、已启用推理的模型 ID（通常为 `Namespace/model-name`）。默认 Base URL 是 `https://api-inference.modelscope.cn/v1`，仅在账号经由其它 Host 路由时覆盖 `providers.modelscope.apiBase`。聊天模型 ID 可以带 `modelscope/` 前缀，nanobot 会在发送前移除该路由前缀。

ModelScope 图像生成复用同一 Provider Key，但要配置在 `tools.imageGeneration`，而不是模型 Preset 中：

```json
{
  "tools": {
    "imageGeneration": {
      "enabled": true,
      "provider": "modelscope",
      "model": "Qwen/Qwen-Image-2512"
    }
  }
}
```

请使用不带 `modelscope/` 前缀的准确图像模型 ID；图像客户端会原样发送并处理 ModelScope 的异步提交/轮询流程。示例使用 [`Qwen/Qwen-Image-2512`](https://modelscope.cn/models/Qwen/Qwen-Image-2512)。支持的尺寸、宽高比和完整设置请看[图像生成](image-generation.md#modelscope)。

### Ollama

按照[本地模型配方](provider-cookbook.md#recipe-ollama-local-model)准备 Ollama，再让 nanobot 连接它的 OpenAI 兼容地址。

```json
{
  "providers": {
    "ollama": {
      "apiBase": "http://localhost:11434/v1"
    }
  },
  "modelPresets": {
    "primary": {
      "provider": "ollama",
      "model": "llama3.2",
      "maxTokens": 4096,
      "contextWindowTokens": 32768
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "primary"
    }
  }
}
```

大多数 Ollama 环境不需要 API Key。

Ollama 会通过每个模型自己的 Chat Template 渲染 OpenAI 兼容的消息与工具。如果普通模型回复很快，但使用工具的 Turn 显示 Prompt Cache 复用率很低，请先诊断渲染后的 Template，不要直接修改 nanobot 的上下文或记忆设置。
[Ollama Prompt Cache 指南](../guides/configure-ollama-prompt-cache.md)解释了日志特征和一项经过测试的 `llama3.1:8b` workaround。

### vLLM 或其他本地 OpenAI 兼容服务

```json
{
  "providers": {
    "vllm": {
      "apiBase": "http://127.0.0.1:8000/v1",
      "apiKey": "EMPTY"
    }
  },
  "modelPresets": {
    "primary": {
      "provider": "vllm",
      "model": "served-model-name",
      "maxTokens": 8192,
      "contextWindowTokens": 65536
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "primary"
    }
  }
}
```

有些 OpenAI 兼容本地服务虽然不会验证 API Key，却仍要求该字段为非空值。

### LM Studio

```json
{
  "providers": {
    "lmStudio": {
      "apiBase": "http://localhost:1234/v1"
    }
  },
  "modelPresets": {
    "primary": {
      "provider": "lm_studio",
      "model": "local-model",
      "maxTokens": 4096,
      "contextWindowTokens": 32768
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "primary"
    }
  }
}
```

配置 Key 可以使用 camelCase 或 snake\_case。模型 Preset 中的 Provider 名称应使用注册表名称，例如 `lm_studio`。

### AWS Bedrock

根据你的 AWS 环境，Bedrock 可以使用 AWS 凭据链、Profile、Region 或 Bedrock Bearer Token。

```json
{
  "providers": {
    "bedrock": {
      "region": "us-east-1",
      "profile": "default"
    }
  },
  "modelPresets": {
    "primary": {
      "provider": "bedrock",
      "model": "bedrock/anthropic.claude-sonnet-4-5-20250929-v1:0",
      "maxTokens": 8192,
      "contextWindowTokens": 200000
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "primary"
    }
  }
}
```

Bedrock 专用说明请查看[配置参考中的 Provider](configuration.md#providers)。

### OAuth Provider

有些 Provider 不在 `config.json` 中使用 API Key。

OpenAI Codex：

```bash
nanobot provider login openai-codex --set-main
```

WebUI 在线读取账户可用的 Codex 模型目录，包括当前上下文窗口和推理强度信息。服务无法访问时，仍提供一个较小的兼容目录。

连续三次 WebSocket 传输失败且未获得完整回复后，同一已登录会话的后续尝试会使用 HTTP。重放与取消仍由现有重试策略控制。WebSocket 日志包含请求字节数、首个事件耗时和关闭码；未知关闭原因会被隐藏。

符合条件的 X Premium / Grok 订阅可以运行：

```bash
nanobot provider login xai-grok --set-main
```

该命令选择 `xai-grok/grok-4.6`。WebUI 从 xAI 在线目录读取可用的订阅模型，因此新模型不必等待 nanobot 发版才显示。在线信息会缓存并补充 nanobot 的模型标签；暂时无法访问时保留最近成功目录或小型内置目录。模型目录也决定是否提供托管的 `x_search`：不支持的模型仍可运行，但没有托管 X Search。启用后，Grok 可以搜索 X 帖子并返回内联来源链接，不必调用本地工具。凭据保存在当前实例的 `auth/xai.json`（默认 `~/.nanobot/auth/xai.json`），不写入 `config.json`，也不与 Grok Build 共用凭据文件。托管 X Search 默认启用，可通过 WebUI 开关或 `providers.xaiGrok.extraBody.tools: []` 关闭。

这是 xAI 订阅 OAuth，不是 X Developer OAuth。它遵循 [Grok Build](https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-pager/docs/user-guide/02-authentication.md) 公开的客户端契约；xAI 可能独立修改该上游契约。

GitHub Copilot：

也可以在 WebUI 模型设置中登录。复制登录对话框里的设备码，点击**打开 GitHub**，在 GitHub 输入设备码并授权。保持对话框打开，nanobot 会自动检测授权并刷新目录；关闭对话框会取消待完成的登录，不替换已保存的凭据。远程浏览器同样可用，不需要在网关主机打开浏览器。

终端登录命令：

```bash
nanobot provider login github-copilot --set-main
```

WebUI 读取当前 Copilot 账户可用的模型，仅列出 nanobot 的 Copilot Chat Completions 或 Responses 传输可以安全调用的条目。

每条命令都会登录所选 Provider，并将它当前的默认模型设为活动模型。OpenAI Codex 和符合条件的 GitHub Copilot 模型会参与 [Responses 状态保留](configuration.md#responses-state-and-compaction)，原生压缩仍取决于 Provider 能力。OAuth Provider 不能作为自动 Fallback。代理、无界面登录、模型名称和配置 Key 相关错误，请查看[故障排查](../advanced/troubleshooting.md#provider-and-model-problems)。

## Provider 的最终选择规则

推荐使用 `agents.defaults.modelPreset` 选中具名 Preset。最终模型参数按以下顺序确定：

1. `agents.defaults.modelPreset` 引用的具名 `modelPresets` 条目；
2. 如果没有，则使用由 `agents.defaults.model`、`provider`、`maxTokens`、`contextWindowTokens`、`temperature` 等字段组成的隐式 `default` Preset。

Provider 的实际选择遵循这些规则：

- 当前 Preset 或隐式默认配置中明确写出的 `provider` 优先；
- `provider: "auto"` 会依次尝试模型名称关键字、已配置 Key、本地基础 URL 和网关 Provider；
- OpenRouter、AiHubMix 等网关 Provider 能路由多个模型系列，因此模型名称必须对该网关有效；
- 本地 Provider 通常应该明确写出，因为 `llama3.2` 这样的通用本地模型名称不一定包含 Provider 关键字。

### 模型名称前缀

`family/model-name` 并不总是表示要选择 `family` Provider。只有当前 Provider 为 `"auto"` 时，才会根据前缀推断 Provider。

- 明确设置的 Provider 优先：`provider: "openrouter"` 搭配 `model: "anthropic/claude-sonnet-4.5"` 会调用 OpenRouter，而不是 Anthropic；
- 使用 `provider: "auto"` 时，如果前缀与已经配置的内置或具名自定义 Provider 匹配，就可以选中该 Provider。请求发出前会移除具名自定义前缀，因此 `companyProxy/gpt-4o-mini` 会以 `gpt-4o-mini` 发送给上游；
- 明确使用具名自定义 Provider 时，模型名称会保持原样。`provider: "companyProxy"` 搭配 `model: "openai/gpt-4o-mini"`，会把 `openai/gpt-4o-mini` 原样发给 `companyProxy`。

使用 `anthropic/claude-sonnet-4.5` 这类网关目录 ID 时，请在 Preset 中固定 `provider`。

## 模型 Preset

模型 Preset 是推荐的模型配置入口。需要具名模型选项、运行时 `/model` 切换或可复用的 Fallback 目标时，都应该使用它。

Provider 的目录可提供推理强度建议，也允许填写自定义值。为新预设选择目录模型时，可以初始化上下文窗口；已有预设和手动填写的上下文值会保留，目录中的输出上限不会自动提高预设的输出预算。字段详见[模型预设配置](configuration.md#model-presets)。

OpenAI Responses、OpenAI Codex、Azure OpenAI Responses 和符合条件的 GitHub Copilot 模型可保留服务端返回的会话状态；[原生上下文压缩](configuration.md#responses-state-and-compaction)取决于 Provider 支持。WebUI 提供 OpenAI 网页搜索、Codex Fast 模式和 Grok X Search 开关。

```json
{
  "modelPresets": {
    "fast": {
      "provider": "openrouter",
      "model": "anthropic/claude-sonnet-4.5",
      "maxTokens": 4096,
      "contextWindowTokens": 65536,
      "temperature": 0.1
    },
    "deep": {
      "provider": "anthropic",
      "model": "claude-opus-4-5",
      "maxTokens": 8192,
      "contextWindowTokens": 200000,
      "temperature": 0.1
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "fast"
    }
  }
}
```

Preset 名称 `default` 保留给由 `agents.defaults` 组成的隐式设置。不要定义 `modelPresets.default`；旧配置需要回到直接的 `agents.defaults.*` 字段时，请使用 `/model default`。

## Fallback 模型

Provider 暂时失败、触发限流或模型不可用时，可以使用 Fallback。候选模型应能处理相同规模的任务和工具调用。优先使用 Fallback Preset，让每个候选项都有名称和完整的 Provider、模型、生成参数及上下文窗口配置。

```json
{
  "modelPresets": {
    "fast": {
      "provider": "openrouter",
      "model": "anthropic/claude-sonnet-4.5",
      "maxTokens": 4096,
      "contextWindowTokens": 65536,
      "temperature": 0.1
    },
    "deep": {
      "provider": "anthropic",
      "model": "claude-opus-4-5",
      "maxTokens": 8192,
      "contextWindowTokens": 200000,
      "temperature": 0.1
    },
    "localSmall": {
      "provider": "ollama",
      "model": "llama3.2",
      "maxTokens": 4096,
      "contextWindowTokens": 32768,
      "temperature": 0.2
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "fast",
      "fallbackModels": ["deep", "localSmall"]
    }
  }
}
```

`fallbackModels` 中的字符串是 Preset 名称，不是原始模型名称。当前 Preset 失败后，nanobot 会按顺序尝试。每个 Fallback Preset 都使用自己的 `provider`、`model`、`maxTokens`、`contextWindowTokens`、`temperature` 和可选 `reasoningEffort`。

只有某个模型不值得单独命名为 Preset 时，才使用内联 Fallback 对象：

```json
{
  "modelPresets": {
    "fast": {
      "provider": "openrouter",
      "model": "anthropic/claude-sonnet-4.5",
      "maxTokens": 4096,
      "contextWindowTokens": 65536
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "fast",
      "fallbackModels": [
        {
          "provider": "deepseek",
          "model": "deepseek-v4-pro",
          "maxTokens": 4096,
          "contextWindowTokens": 262144
        }
      ]
    }
  }
}
```

`fallbackModels` 应放在 `agents.defaults` 下，不要放进各个 Preset。如果 Fallback 候选项的上下文窗口更小，nanobot 会按活动链中最小的窗口构建上下文，保证所有候选模型都能收到同一份 Prompt。哪些失败会触发切换，请查看[配置参考中的模型 Fallback](configuration.md#model-fallbacks)。

## 先做这两项检查

在调试聊天应用前，先运行：

```bash
nanobot status
nanobot agent -m "Hello!"
```

如果 `nanobot agent -m "Hello!"` 失败，可以按现象定位：

| 现象 | 常见原因 |
| --- | --- |
| 401、unauthorized、invalid API key | Key 缺失、过期、复制时带入空白字符，或放在了错误的 Provider 配置块下 |
| model not found | 所选 Provider 或网关中不存在这个模型 ID |
| connection refused | 本地 Provider 服务没有运行，或 `apiBase` 指向了错误端口 |
| provider not found | 活动 Preset 中的 Provider 拼写有误；请使用 `openrouter`、`anthropic`、`ollama`、`vllm`、`lm_studio` 等注册表名称 |
| CLI 正常，聊天应用失败 | Provider 已经可用；请转到[连接聊天应用](../getting-started/chat-apps.md)或[故障排查](../advanced/troubleshooting.md)检查 Gateway 与渠道 |

完整 Provider 表格和高级专用说明，请查看[配置参考中的 Provider](configuration.md#providers)。
