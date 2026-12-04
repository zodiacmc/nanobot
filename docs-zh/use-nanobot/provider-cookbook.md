# Provider 配置配方

已经知道要连接什么，只需要一份可直接修改的配置时，请从这里选择配方。每个配方都会告诉你应该设置什么、运行什么，以及失败通常意味着什么。

如果这是你第一次安装 nanobot，而且还不熟悉终端命令，请先阅读[零技术基础入门](../getting-started/start-without-technical-background.md)。如果想逐个理解配置字段，请先看 [Provider 与模型](providers-and-models.md)，再查看[配置参考中的 Provider](configuration.md#providers)。

下面的配方优先使用**设置 → 模型**。手动 JSON 配置适用于无界面部署或将配置作为代码管理的情况；合并片段时保留已有设置，真实凭据只保存在自己的机器上。

这些配方是示例，不是排名。请选择与你已经准备使用的凭据、Endpoint 和模型 ID 相匹配的那一个。

## 选择配方

先找到与你手中凭据或 Endpoint 相符的一行：

| 你已经有什么 | 使用哪个配方 | 必须相互匹配的内容 |
| --- | --- | --- |
| 网关 Key，以及带模型系列路径的模型 ID，例如 `provider/model-name` | [OpenRouter 网关](#recipe-openrouter-gateway) | API Key、Provider 配置 Key、Preset Provider 和网关模型 ID |
| OpenCode Zen 或 Go Key | [OpenCode Zen 或 Go](#recipe-opencode-zen-or-go) | `OPENCODE_API_KEY`、对应 Zen/Go 的 Provider Key，以及来自相应 OpenCode Endpoint 的模型 ID |
| OpenAI 平台 API Key 和 OpenAI 模型 ID | [OpenAI 直连](#recipe-openai-direct) | `OPENAI_API_KEY`、`provider: "openai"`，以及该账户可用的 OpenAI 模型 |
| Anthropic API Key 和 Anthropic 模型 ID | [Anthropic 直连](#recipe-anthropic-direct) | `ANTHROPIC_API_KEY`、`provider: "anthropic"`，以及不带网关前缀的模型 ID |
| Kimi Coding Plan Key | [Kimi Coding Plan](#recipe-kimi-coding-plan) | `KIMI_CODING_API_KEY`、`provider: "kimi_coding"` 和 `model: "kimi-for-coding"` |
| 一个不属于 nanobot 具名 Provider 的 OpenAI 兼容 `/v1` Endpoint | [自定义 OpenAI 兼容 Provider](#recipe-custom-openai-compatible-provider) | `apiBase`、可选 API Key，以及该 Endpoint 实际提供的模型 ID |
| 本机已经运行 Ollama | [Ollama 本地模型](#recipe-ollama-local-model) | Ollama `apiBase`、已经拉取的模型名称和本地服务状态 |
| vLLM、LM Studio 或其他本地 OpenAI 兼容服务 | [vLLM 或 LM Studio](#recipe-vllm-or-lm-studio) | 本地 `/v1` 基础 URL、服务要求的 Key，以及实际提供的模型名称 |
| 一个主模型和一个或多个备用模型 | [Fallback Preset](#recipe-fallback-presets) | `modelPresets` 中的具名 Preset，以及 `agents.defaults.fallbackModels` 对它们的引用 |
| 已经能正常工作的 Agent 和一个 Langfuse 项目 | [Langfuse 追踪](#recipe-langfuse-tracing) | Langfuse 环境变量必须存在于启动 nanobot 的同一个进程环境中 |

## 怎样使用一份配方

1. 安装 nanobot，运行 `nanobot webui`。
2. 打开**设置 → 模型 → 新建预设**；如果显示**转换为预设**，先完成转换。
3. 在 **Provider** 中选择配方对应的连接，或通过**添加 Provider**保存凭据和地址。
4. 选择账户可用的模型；生成参数或指定请求 API 在**高级选项**中设置。
5. 保存预设，在聊天输入框中选中。
6. 发送 `Hello!`，确认正常回复后再连接聊天应用。

配置备用模型时，先创建各个预设，再在**设置 → 模型**中启用并排序。第一个启用的预设为主模型，后面的为备用模型。

活动模型通常应该来自 `agents.defaults.modelPreset`，这个名称必须指向 `modelPresets` 中的一个条目。旧配置仍可直接使用 `agents.defaults.provider` 和 `agents.defaults.model`，但 Preset 更方便切换，也更容易复用为 Fallback。

## 设置 Secret

使用环境变量，可以避免把 API Key 写进配置文件。

请使用所选配方中出现的变量名称。下面只以 `OPENROUTER_API_KEY` 为例；OpenAI 直连使用 `OPENAI_API_KEY`，Anthropic 直连使用 `ANTHROPIC_API_KEY`，自定义 Endpoint 则可以使用你在 `config.json` 中引用的任何变量名。

**macOS / Linux**

```bash
export OPENROUTER_API_KEY="sk-or-v1-..."
nanobot agent -m "Hello!"
```

**Windows PowerShell**

```powershell
$env:OPENROUTER_API_KEY = "sk-or-v1-..."
nanobot agent -m "Hello!"
```

以上方式设置的环境变量只对当前终端有效。使用 systemd、Docker、LaunchAgent 或远程 Shell 等长期运行方式时，请先在对应服务的环境中设置变量，再启动 nanobot。

## 配方：OpenRouter 网关

在**设置 → 模型 → 新建预设**选择 OpenRouter，需要时通过 **Provider → 添加 Provider** 填写 API Key。选择账户可用的模型，保存后在聊天中选中。

当一份 API Key 可以路由多个托管模型系列时，使用这个配方。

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
      "model": "anthropic/claude-sonnet-4.5",
      "maxTokens": 4096,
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

验证：

```bash
nanobot status
nanobot agent -m "Hello!"
```

如果出现 `401` 或 `unauthorized`，请确认 `OPENROUTER_API_KEY` 在启动 nanobot 的同一个终端或服务环境中可见。如果出现 `model not found`，请选择 OpenRouter 为你的账户列出的模型 ID。

## 配方：OpenCode Zen 或 Go

在**设置 → 模型 → 新建预设**选择与账户对应的 OpenCode Zen 或 OpenCode Go，添加凭据，选择该地址提供的模型并保存，再在聊天中选中。

凭据来自 OpenCode Zen 或 OpenCode Go 时，使用这个配方。两者都使用 `OPENCODE_API_KEY`；请根据准备使用的订阅或余额，选择匹配的 Provider 配置块。

OpenCode Zen：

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
      "maxTokens": 4096,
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

OpenCode Go：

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
      "maxTokens": 4096,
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

验证：

```bash
nanobot status
nanobot agent -m "Hello!"
```

请选择对应 Zen 或 Go 地址通过 Chat Completions 或 Responses 提供的模型。Auto 模式下，OpenCode Go 的 `muse-spark-1.2-contributor` 和 `muse-spark-1.3-contributor` 使用 Responses，其他模型默认用 Chat Completions。其他 Responses 模型只有在服务支持时才显式选择该 API。这些连接不支持 Anthropic Messages 模型。详见[预设 API 设置](configuration.md#preset-request-api)。

## 配方：OpenAI 直连

在**设置 → 模型 → 新建预设**选择 OpenAI，添加 API Key 并选择账户可用的模型，保存后在聊天中选中。除非地址要求指定协议，否则请求 API 保持 Auto。

你拥有 OpenAI API Key，并且想直接调用 OpenAI 而不是经过网关时，使用这个配方。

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
      "maxTokens": 4096,
      "contextWindowTokens": 128000,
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

验证：

```bash
OPENAI_API_KEY="sk-..." nanobot agent -m "Hello!"
```

如果 Shell 不支持内联环境变量，请先设置 `OPENAI_API_KEY`，再运行 `nanobot agent -m "Hello!"`。请求 API 通常保持 Auto；需要指定时，在预设的**高级选项**中设置，详见[预设 API 设置](configuration.md#preset-request-api)。旧配置仍有 `apiType` 时，请按照[迁移说明](configuration.md#legacy-openai-api-selector-migration)处理。

## 配方：Anthropic 直连

在**设置 → 模型 → 新建预设**选择 Anthropic，添加 API Key，选择账户可用的 Claude 模型并保存，再在聊天中选中。

Key 来自 Anthropic，而且模型名称是 Anthropic 模型 ID、不是 OpenRouter 模型路径时，使用这个配方。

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
      "model": "claude-sonnet-4-5",
      "maxTokens": 4096,
      "contextWindowTokens": 200000,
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

验证：

```bash
ANTHROPIC_API_KEY="sk-ant-..." nanobot agent -m "Hello!"
```

`anthropic/claude-sonnet-4.5` 这种名称是网关风格的模型路径，应该与 `provider: "openrouter"` 搭配，不能用于 `provider: "anthropic"`。

如果使用 Anthropic 兼容代理，请保持 Preset Provider 为 `anthropic`，并设置 `providers.anthropic.apiBase`：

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
      "model": "claude-sonnet-4-5",
      "maxTokens": 4096,
      "contextWindowTokens": 200000,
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

具名自定义 Anthropic 兼容连接需要声明 `providers.<name>.api.supportedApis: ["anthropic_messages"]`。未声明时，自定义连接默认使用 Chat Completions。详见[连接请求 API](configuration.md#custom-connection-apis)。

## 配方：Kimi Coding Plan

在**设置 → 模型 → 新建预设**选择 Kimi Coding，添加 Coding Plan Key，选择 `kimi-for-coding` 并保存，再在聊天中选中。

此配方适用于 Kimi Coding Plan。推荐专用 `kimi_coding` Provider，它会选择所需的 Anthropic Messages API 和服务默认值。通用自定义连接必须显式声明 Messages，默认的 Chat Completions 协议不适用。

```json
{
  "providers": {
    "kimiCoding": {
      "apiKey": "${KIMI_CODING_API_KEY}"
    }
  },
  "modelPresets": {
    "kimiCoding": {
      "provider": "kimi_coding",
      "model": "kimi-for-coding",
      "maxTokens": 4096,
      "temperature": 0.1
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "kimiCoding"
    }
  }
}
```

验证：

```bash
nanobot status
nanobot agent -m "Hello!"
```

默认基础 URL 为 `https://api.kimi.com/coding/v1`。该 Endpoint 要求使用 Claude 兼容的 `User-Agent`；nanobot 默认发送 `claude-code/0.1.0`。如果账户要求其他值，请通过 `providers.kimiCoding.extraHeaders.User-Agent` 覆盖。

## 配方：自定义 OpenAI 兼容 Provider

打开**设置 → 模型 → 新建预设 → Provider → 添加 Provider**，创建自定义连接并填写地址及所需 Key。选择服务提供的模型，保存预设后在聊天中选中。

服务兼容 OpenAI，但没有对应的 nanobot 具名 Provider 时，使用这个配方。

```json
{
  "providers": {
    "custom": {
      "apiKey": "${CUSTOM_API_KEY}",
      "apiBase": "https://api.example.com/v1"
    }
  },
  "modelPresets": {
    "primary": {
      "provider": "custom",
      "model": "provider-model-name",
      "maxTokens": 4096,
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

先确认 Endpoint 本身可用，再判断是否是 nanobot 的问题：

```bash
curl -sS https://api.example.com/v1/models -H "Authorization: Bearer $CUSTOM_API_KEY"
nanobot agent -m "Hello!"
```

替换示例地址，并在当前终端设置 `CUSTOM_API_KEY`。只有服务不要求鉴权时才省略请求头。成功读取模型列表不代表所选模型支持工具调用。

`apiBase` 是 HTTP 基础 URL，不是模型名称。服务要求版本路径时要一并写上，例如 `/v1`。如果服务要求非空 Key 却不会验证内容，可以使用 `"apiKey": "EMPTY"` 之类的占位值。

有多个自定义 Endpoint 时，不要全部塞进同一个 `custom` 配置块。请在 `providers` 下分别命名，并在 Preset 中引用同一个名称：

```json
{
  "providers": {
    "workProxy": {
      "apiKey": "${WORK_PROXY_API_KEY}",
      "apiBase": "https://proxy.example.com/v1"
    },
    "lab-local": {
      "apiBase": "http://127.0.0.1:8000/v1"
    }
  },
  "modelPresets": {
    "work": {
      "provider": "workProxy",
      "model": "gpt-4o-mini",
      "maxTokens": 4096,
      "contextWindowTokens": 65536,
      "temperature": 0.1
    },
    "lab": {
      "provider": "lab-local",
      "model": "served-model-name",
      "maxTokens": 4096,
      "contextWindowTokens": 65536,
      "temperature": 0.1
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "work"
    }
  }
}
```

这些自定义名称定义直连连接。`apiBase` 必填；服务允许匿名或占位凭据时，`apiKey` 可不填。使用 [`providers.<name>.api`](configuration.md#custom-connection-apis) 声明支持的协议和默认协议。Anthropic 兼容地址使用 `supportedApis: ["anthropic_messages"]`；模型预设可以从连接声明的范围内选择协议。

## 配方：Ollama 本地模型

先按下面步骤准备服务，再打开**设置 → 模型 → 新建预设**，选择或添加地址为 `http://localhost:11434/v1` 的 Ollama 连接，选择已下载的模型并保存，在聊天中选中。nanobot 在容器或另一台电脑运行时，`localhost` 指向它所在的主机；请改成 nanobot 能访问的地址。

还没有安装 Ollama 时，按照[官方快速入门](https://docs.ollama.com/quickstart)或 [Linux 安装说明](https://docs.ollama.com/linux)准备。保持 Ollama 应用或服务运行；如果没有服务运行，可以在终端执行 `ollama serve` 并保持该终端打开。应用或系统服务已经占用端口时，不要重复启动。在另一个终端下载模型并确认它出现在列表中：

```bash
ollama pull llama3.2
ollama list
```

在 nanobot 中使用列表中的完整模型名称。下载需要联网和磁盘空间；后续推理在运行 Ollama 的机器上进行。

```json
{
  "providers": {
    "ollama": {
      "apiBase": "http://localhost:11434/v1"
    }
  },
  "modelPresets": {
    "local": {
      "provider": "ollama",
      "model": "llama3.2",
      "maxTokens": 2048,
      "contextWindowTokens": 32768,
      "temperature": 0.2
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "local"
    }
  }
}
```

验证：

```bash
curl -sS http://localhost:11434/v1/models
```

在 WebUI 选中本地预设并发送 `Hello!`。CLI 测试使用自己的会话和默认模型选择；如需让本地预设成为全局主模型，在**设置 → 模型**中启用并移至首位。

本地推理不等于禁用联网工具。处理仅限本地的文档时，请关闭**网页访问**，避免云端备用模型和远程集成，并检查命令执行权限。命令即使在沙箱内也可能联网；严格离线还需要主机或容器网络控制。参阅[本地工具安全](../guides/secure-local-ai-agent.md)。

看到 `connection refused`，通常表示 Ollama 没有运行，或者 `apiBase` 端口不对。如果所有回复都很慢，可以换用更小的本地模型，或调低 `contextWindowTokens`。

如果直接调用 Ollama 很快，但工具调用会反复评估数千个 Prompt Token，模型的聊天模板可能在请求间移动了工具定义。请阅读[改善 Ollama 工具调用缓存复用](../guides/configure-ollama-prompt-cache.md)，按步骤诊断，再考虑该模型专用的替代模板。

## 配方：vLLM 或 LM Studio

先启动本地模型服务，再通过**设置 → 模型 → 新建预设**添加连接，填写本地 `/v1` 地址及所需 Key。输入服务提供的模型名称，保存后在聊天中选中。

本地服务提供 OpenAI 兼容 `/v1` API 时，使用这个配方。

```json
{
  "providers": {
    "vllm": {
      "apiBase": "http://127.0.0.1:8000/v1",
      "apiKey": "EMPTY"
    }
  },
  "modelPresets": {
    "local": {
      "provider": "vllm",
      "model": "served-model-name",
      "maxTokens": 4096,
      "contextWindowTokens": 65536,
      "temperature": 0.2
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "local"
    }
  }
}
```

LM Studio 请改用它的本地基础 URL 和 Provider 名称：

```json
{
  "providers": {
    "lmStudio": {
      "apiBase": "http://localhost:1234/v1"
    }
  },
  "modelPresets": {
    "local": {
      "provider": "lm_studio",
      "model": "local-model",
      "maxTokens": 2048,
      "contextWindowTokens": 32768
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "local"
    }
  }
}
```

配置 Key 可以是 `lmStudio` 或 `lm_studio`，但 Preset Provider 应使用注册表名称 `lm_studio`。

## 配方：Fallback Preset

在**设置 → 模型**中创建并启用各个预设，将主模型放在首位，备用模型排在后面。在依赖备用顺序之前，先逐个选择预设并确认聊天正常。

某一家 Provider 偶尔限流、某个模型成本较高，或者你希望保留本地备用模型时，使用这个配方。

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
      "model": "claude-sonnet-4-5",
      "maxTokens": 4096,
      "contextWindowTokens": 200000,
      "temperature": 0.1
    },
    "local": {
      "provider": "ollama",
      "model": "llama3.2",
      "maxTokens": 2048,
      "contextWindowTokens": 32768,
      "temperature": 0.2
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "fast",
      "fallbackModels": ["deep", "local"]
    }
  }
}
```

`fallbackModels` 属于 `agents.defaults`。其中的字符串是 Preset 名称，不是原始模型名称。nanobot 会先尝试活动 Preset，再按顺序尝试 Fallback Preset。

候选模型必须符合实际任务需求。如果本地 Fallback 的上下文窗口更小，nanobot 就必须按活动链中的最小窗口构建上下文。

## 配方：Langfuse 追踪

智能体已经正常工作，现在需要追踪 OpenAI 兼容连接或 Codex OAuth 调用时，使用此配方。

在运行 nanobot 的同一个 Python 环境中安装可选包：

```bash
nanobot plugins enable langfuse
```

启动 nanobot 前设置环境变量：

```bash
export LANGFUSE_SECRET_KEY="sk-lf-..."
export LANGFUSE_PUBLIC_KEY="pk-lf-..."
export LANGFUSE_BASE_URL="https://cloud.langfuse.com"
nanobot agent -m "Hello!"
```

PowerShell：

```powershell
$env:LANGFUSE_SECRET_KEY = "sk-lf-..."
$env:LANGFUSE_PUBLIC_KEY = "pk-lf-..."
$env:LANGFUSE_BASE_URL = "https://cloud.langfuse.com"
nanobot agent -m "Hello!"
```

Langfuse 不是 `config.json` 中的模型 Provider。它通过环境变量配置，追踪支持的 OpenAI 兼容调用，也通过 Langfuse 原生 SDK 追踪 Codex OAuth 调用。其他未使用这两条路径的原生 Provider 可能不会产生追踪记录。

## 配方：在运行时切换模型

已经创建多个 Preset，并且正在受支持的渠道中聊天时，可以这样切换。

```json
{
  "modelPresets": {
    "fast": {
      "provider": "openrouter",
      "model": "anthropic/claude-sonnet-4.5",
      "maxTokens": 4096,
      "contextWindowTokens": 65536
    },
    "local": {
      "provider": "ollama",
      "model": "llama3.2",
      "maxTokens": 2048,
      "contextWindowTokens": 32768
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "fast"
    }
  }
}
```

在聊天中输入：

```text
/model
/model local
/model fast
```

`/model` 会把选择保存在当前 Session 中，但不会重写 `config.json`。该选择在重启后仍然保留，不影响其它 Session；正在进行的 Turn 继续使用开始时的模型。

## 快速判断失败原因

| 现象 | 通常意味着 | 先检查什么 |
| --- | --- | --- |
| `401`、`unauthorized` 或 `invalid API key` | Key 缺失、错误、过期，或放在了错误的 Provider 下 | 确认环境变量已设置，或在启动 nanobot 的同一终端或服务中重新设置；不要打印密钥值 |
| `model not found` | 模型 ID 不属于所选 Provider 或网关 | 对照 `modelPresets.<name>.provider` 与 `modelPresets.<name>.model` |
| `connection refused` | 本地服务没有运行，或 `apiBase` 的端口、路径有误 | 运行 `curl <apiBase>/models` |
| `provider not found` | Provider 名称拼错，或误用了配置 Key 而不是注册表名称 | 使用 `openrouter`、`openai`、`anthropic`、`ollama`、`vllm`、`lm_studio` 等名称 |
| Langfuse 没有追踪记录 | 环境变量缺失、活动 Python 环境未安装 `langfuse`，或使用了 Codex OAuth 以外的不受支持原生 Provider | 运行 `python -m pip show langfuse`，再从同一个环境重启 nanobot |

## 接下来查哪里

| 你的问题 | 对应文档 |
| --- | --- |
| 字段含义和 Provider 解析规则 | [Provider 与模型](providers-and-models.md) |
| 完整 Schema 和 Provider 表 | [配置参考中的 Provider](configuration.md#providers) |
| Langfuse 详细说明 | [配置参考中的 Langfuse 可观测性](configuration.md#langfuse-observability) |
| 首次运行失败的诊断方法 | [故障排查](../advanced/troubleshooting.md) |
