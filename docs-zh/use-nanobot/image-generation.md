# 生成与编辑图像

nanobot 可以通过 `generate_image` 工具生成和编辑图像。先在 WebUI 设置中启用它，然后像平时聊天一样描述你想要的图片；Agent 会自行判断何时调用工具，也能在同一段对话中继续修改刚刚生成的图片。

这项功能默认关闭。打开 **Settings → Capabilities → Image generation**，选择已配置的提供商与模型，启用并保存。运行中的 Gateway 会立即应用修改；手动管理部署时，可使用下文的配置片段。

## 快速设置

**通过 WebUI 设置**

1. 尚未配置图像提供商凭据时，先从 **Settings → Models → Provider → Add provider** 添加。
2. 打开 **Settings → Capabilities → Image generation**。
3. 选择 Provider 和图像模型，然后启用图像生成。
4. 保存后，让 nanobot 生成一张简单图片进行测试。如果 Gateway 无法实时应用该修改，WebUI 会提示你重启。

手动配置

下面的片段使用当前内置默认值，目的是给出一份可以直接看懂的完整 JSON，而不是推荐某个 Provider。请将 `provider` 和 `model` 换成你准备使用、且 nanobot 支持的图像 Provider 与模型。

```json
{
  "providers": {
    "openrouter": {
      "apiKey": "${OPENROUTER_API_KEY}"
    }
  },
  "tools": {
    "imageGeneration": {
      "enabled": true,
      "provider": "openrouter",
      "model": "openai/gpt-5.4-image-2"
    }
  }
}
```

Custom、AIHubMix、MiniMax、Gemini、Ollama、StepFun、智谱和 ModelScope 的配置示例，请查看 [Provider 说明](#provider-notes)。

> [!TIP]
> API Key 最好通过环境变量提供。nanobot 启动时会从环境中解析 `${VAR_NAME}` 形式的值。

## 在 WebUI 中使用

1. 打开设置，选好已经配置的 Provider 和模型，并启用**图像生成**。
2. 在聊天中描述你想生成或修改的图片。
3. 如果默认尺寸不合适，请在要求中明确写出宽高比或大小。
4. 编辑现有图片时，请附上参考图。

生成结果会作为 Assistant 媒体直接显示在聊天中。接着说“画面暖一些”“换掉背景”或“再做一个 16:9 版本”，Agent 就可以复用最近生成的图片继续修改。

WebUI 不会向用户暴露 Provider 的存储细节。Agent 能在内部看到已保存图片的路径，并在迭代编辑时把它作为 `reference_images` 再次传给 `generate_image`。

## 配置项

### 命名的自定义连接

可以选择在 **Settings → Models → Manage providers** 创建的自定义连接。图像生成使用其保存的连接 ID、URL、密钥和代理，重命名不会改变连接身份，也不必另建一个名为 `custom` 的连接。

选择命名自定义连接时，会在其 URL 上使用 **OpenAI Images API**。确认端点支持 `/images/generations`，只支持聊天不代表支持图像。已有内置图像适配器和旧 `custom` 连接保持原有行为；未知或已删除的连接不会被另一个提供商自动替代。

图像设置的 **Advanced options** 中可用 **Headers** 和 **Body parameters** 定义仅对图像请求生效的差异，对应 `tools.imageGeneration.extraHeaders` 和 `extraBody`。留空时继承提供商默认值。请求头名称不区分大小写；每个请求体键都会整体替换对应值，包括嵌套对象和数组，之后才进行适配器特有的请求组装。只使用图像提供商文档明确支持的选项，水印控制没有通用的字段名称或位置。

在 WebUI 更换图像提供商时，这些覆盖项会被清空，防止凭据随选择带到另一个端点。保存后通过现有图像工具热加载生效，不改变聊天模型设置、提示词和工具结构。提供商请求头不会被附加到生成图片的下载请求中。

已有安装不需要迁移。旧版本会忽略新的图像专用字段，也无法解析命名自定义图像连接。降级前，先选择目标版本支持的提供商，并检查它必需的请求设置。

| 配置项 | 类型 | 默认值 | 作用 |
| --- | --- | --- | --- |
| `tools.imageGeneration.enabled` | boolean | `false` | 注册 `generate_image` 工具 |
| `tools.imageGeneration.provider` | string | `"openrouter"` | 当前内置默认图像 Provider。可选值：`openrouter`、`openai`、`openai_codex`、`custom`、`aihubmix`、`minimax`、`gemini`、`ollama`、`stepfun`、`zhipu`、`modelscope` |
| `tools.imageGeneration.model` | string | `"openai/gpt-5.4-image-2"` | Provider 中的模型名称 |
| `tools.imageGeneration.defaultAspectRatio` | string | `"1:1"` | Prompt 和工具调用均未指定比例时使用的默认宽高比 |
| `tools.imageGeneration.defaultImageSize` | string | `"1K"` | 默认尺寸提示，例如 `1K`、`2K`、`4K` 或 `1024x1024` |
| `tools.imageGeneration.maxImagesPerTurn` | number | `4` | 单次工具调用允许的最大 `count`；有效范围为 `1` 至 `8` |
| `tools.imageGeneration.saveDir` | string | `"generated"` | 生成文件在 nanobot 媒体目录下所用的相对目录 |

图像生成会复用普通 Provider 的配置字段：

| 配置项 | 作用 |
| --- | --- |
| `providers.<name>.apiKey` | Provider API Key，建议写成 `${ENV_VAR}` |
| `providers.<name>.apiBase` | 可选的自定义基础 URL |
| `providers.<name>.extraHeaders` | 合并到 Provider 请求中的 Header |
| `providers.<name>.extraBody` | 合并到 Provider 请求 Body 中的额外 JSON 字段 |
| `providers.<name>.useProxy` | 为提供商请求及返回图片的 URL 下载启用共享的 `network.proxy` 地址 |

对于返回图片 URL 的提供商，直接下载会使用 DNS 固定。提供商启用 `useProxy` 时使用 `network.proxy`，nanobot 会检查初始 URL 及每次重定向，拒绝格式错误的 URL 和本机可识别的私有或内部目标。本地 DNS 无法解析的主机名交给该可信代理，由代理负责最终解析与网络出口。这些下载不会使用进程级代理环境变量。

配置键既可以使用 camelCase，也可以使用 snake\_case。本文统一使用 camelCase，以便与 `config.json` 保持一致。

## Provider 说明

先在 **Settings → Models** 添加或编辑下述提供商连接，再在 **Settings → Capabilities → Image generation** 选择提供商和图像模型。连接专用请求头、请求体和代理位于提供商编辑器的 **Advanced options**。JSON 示例供手动部署使用。

### OpenRouter

OpenRouter 通过类似 Chat Completions 的响应返回图像。配置如下：

```json
{
  "tools": {
    "imageGeneration": {
      "enabled": true,
      "provider": "openrouter",
      "model": "openai/gpt-5.4-image-2"
    }
  }
}
```

如果需要用参考图进行编辑，请选择同时支持图像生成和图像编辑的模型。

### OpenAI Codex

通过 `nanobot provider login openai-codex` 登录，再在 **Settings → Capabilities → Image generation** 选择 **OpenAI Codex** 和 `gpt-image-2`。图像生成使用你的 Codex 订阅。

手动配置：

```json
{
  "tools": {
    "imageGeneration": {
      "enabled": true,
      "provider": "openai_codex",
      "model": "gpt-image-2"
    }
  }
}
```

可以从文本生成图片，也可以提供参考图编辑已有图片。

### Custom（OpenAI 兼容）

如果服务实现了同步 OpenAI Images API，可以使用 `custom` 图像 Provider：

```text
POST /v1/images/generations
```

响应必须通过 `data[].b64_json` 或 `data[].url` 返回生成的图片。Replicate 的 `/v1/models/{owner}/{model}/predictions` 等原生预测 API 并不直接兼容；除非先在它们前面部署一个 OpenAI 兼容网关。

配置示例：

```json
{
  "providers": {
    "custom": {
      "apiKey": "${CUSTOM_IMAGE_API_KEY}",
      "apiBase": "https://api.example.com/v1"
    }
  },
  "tools": {
    "imageGeneration": {
      "enabled": true,
      "provider": "custom",
      "model": "your-model-name"
    }
  }
}
```

`apiBase` 必须设置。这个 Provider 会按照 OpenAI Images API 的格式向 `{apiBase}/images/generations` 发送请求，并使用 `response_format: "b64_json"`。本地或无需身份验证的端点可以不填 `apiKey`。通用 `custom` Provider 不支持使用参考图编辑。

`extraBody` 最后才会合并进请求 Body，因此可以用它适配 Provider 的特殊要求。例如：

- Agnes AI 的文档说明它返回图片 URL，因此应设置 `"extraBody": {"response_format": "url"}`。
- Together AI 的文档使用 `"response_format": "base64"`，所以需要覆盖默认值。
- 火山引擎 Ark 的 Seedream 模型可能要求 `"2K"`、`"3K"`、`"4K"` 或明确的宽高。请把 `tools.imageGeneration.defaultImageSize` 或 `providers.custom.extraBody.size` 设为所选模型支持的值。

为了与 nanobot 默认设置兼容，Custom Provider 会把 `defaultImageSize: "1K"` 映射为 `1024x1024`；其他明确的尺寸提示会保持原样传递。

### AIHubMix

AIHubMix 的 `gpt-image-2-free` 通过 AIHubMix 统一预测 API 接入。nanobot 在内部调用：

```text
/v1/models/openai/gpt-image-2-free/predictions
```

配置如下：

```json
{
  "providers": {
    "aihubmix": {
      "apiKey": "${AIHUBMIX_API_KEY}",
      "extraBody": {
        "quality": "low"
      }
    }
  },
  "tools": {
    "imageGeneration": {
      "enabled": true,
      "provider": "aihubmix",
      "model": "gpt-image-2-free"
    }
  }
}
```

`quality: low` 不是必填项。它可以让免费图像模型更快、较少超时，但不会影响接入是否正确。

### MiniMax

`MiniMax-H3-Image` 和 `MiniMax-H3-Image-Highspeed` 最多接收 16 张参考图。可以选 `1K`、`2K`、`4K`，也可以指定 `2720x1536` 这样的尺寸；指定尺寸优先于宽高比。超时请求仍可能完成并计费，重试会发起新一轮生成。`image-01` 仍可用。

MiniMax 的 `image-01` 支持文生图，也支持以主体图为参考的图像编辑。可用宽高比为 `1:1`、`16:9`、`4:3`、`3:2`、`2:3`、`3:4`、`9:16` 和 `21:9`。

```json
{
  "providers": {
    "minimax": {
      "apiKey": "${MINIMAX_API_KEY}"
    }
  },
  "tools": {
    "imageGeneration": {
      "enabled": true,
      "provider": "minimax",
      "model": "image-01",
      "defaultAspectRatio": "1:1"
    }
  }
}
```

### Gemini

nanobot 通过 Google Generative Language API 支持两个 Gemini 图像模型系列：

| 模型 | Endpoint | 是否支持参考图 |
| --- | --- | --- |
| `imagen-4.0-generate-001` | `:predict` | 当前接入不支持 |
| `gemini-2.5-flash-image` | `:generateContent` | 支持 |

如果要用参考图进行编辑，请选择 Gemini Flash 图像模型：

```json
{
  "providers": {
    "gemini": {
      "apiKey": "${GEMINI_API_KEY}"
    }
  },
  "tools": {
    "imageGeneration": {
      "enabled": true,
      "provider": "gemini",
      "model": "gemini-2.5-flash-image"
    }
  }
}
```

Imagen 4 支持 `1:1`、`9:16`、`16:9`、`3:4` 和 `4:3`。不支持的比例会被忽略，由模型使用默认值。`defaultImageSize` 对 Gemini 模型不起作用，尺寸只由 `defaultAspectRatio` 控制。给 Imagen 模型传入参考图时，参考图会被忽略，日志中会记录警告。

### Ollama

Ollama 实验性的原生图像生成 API 既可连接本地服务，也可连接 ollama.com 托管模型。本地地址 `http://localhost:11434/api` 不需要 API Key；只有连接 `https://ollama.com/api` 时才需要设置 `providers.ollama.apiKey`。

```json
{
  "providers": {
    "ollama": {
      "apiBase": "http://localhost:11434/api"
    }
  },
  "tools": {
    "imageGeneration": {
      "enabled": true,
      "provider": "ollama",
      "model": "x/z-image-turbo",
      "defaultAspectRatio": "16:9",
      "defaultImageSize": "2K"
    }
  }
}
```

Ollama 会把 `defaultAspectRatio` 和 `defaultImageSize` 映射为原生的 `width` 与 `height`。当前接入不支持参考图。

### StepFun

阶跃星辰 StepFun 的 `step-image-edit-2` 支持文生图。`step-1x-medium` 还支持**风格参考**编辑，也就是让参考图决定输出图片的视觉风格。

支持的宽高比为 `1:1`、`16:9`、`9:16`、`3:4` 和 `4:3`。尺寸使用 `WIDTHxHEIGHT` 表示，例如 `1024x1024`、`1280x800`、`800x1280`。

```json
{
  "providers": {
    "stepfun": {
      "apiKey": "${STEPFUN_API_KEY}"
    }
  },
  "tools": {
    "imageGeneration": {
      "enabled": true,
      "provider": "stepfun",
      "model": "step-image-edit-2"
    }
  }
}
```

> [!NOTE]
> StepFun Provider 会复用现有的 `providers.stepfun` 配置块，也就是 StepFun LLM API 所使用的同一份配置。`providers.stepfun.apiKey` 只需设置一次，文本和图像生成会共用它。
>
> 使用 `step-image-edit-2` 时，`reference_images` 会被忽略，因为该模型不支持风格参考。需要参考图引导时，请改用 `step-1x-medium`。

#### StepPlan（订阅方案）

StepPlan 是 StepFun 的订阅方案，使用不同的 API 基础 URL。图像生成的 Endpoint 路径不变，只需覆盖 `apiBase`：

```json
{
  "providers": {
    "stepfun": {
      "apiKey": "${STEPFUN_API_KEY}",
      "apiBase": "https://api.stepfun.ai/step_plan/v1"
    }
  },
  "tools": {
    "imageGeneration": {
      "enabled": true,
      "provider": "stepfun",
      "model": "step-image-edit-2"
    }
  }
}
```

`apiBase` 的优先级高于注册表中的默认地址。配置 StepPlan 地址后，图像请求会发送到 `https://api.stepfun.ai/step_plan/v1/images/generations`，与 LLM 调用使用相同的路径前缀。API Key 也与标准 StepFun Provider 共用。

### 智谱

智谱的 `glm-image` 支持文生图。API 返回有效期为 30 天的临时图片 URL；nanobot 会下载图片，并把它重新编码为 Base64 Data URL。

支持的宽高比为 `1:1`、`16:9`、`9:16`、`3:4` 和 `4:3`。尺寸可以写成 `WIDTHxHEIGHT`，例如 `1280x1280`、`1728x960`，也可以使用预设宽高比。

```json
{
  "providers": {
    "zhipu": {
      "apiKey": "${ZAI_API_KEY}"
    }
  },
  "tools": {
    "imageGeneration": {
      "enabled": true,
      "provider": "zhipu",
      "model": "glm-image"
    }
  }
}
```

其他支持的模型有 `cogview-4`、`cogview-4-250304` 和 `cogview-3-flash`。当前接入不支持参考图。

### ModelScope

ModelScope（魔搭社区）API-Inference 通过异步任务支持文生图和图片编辑。

支持的宽高比为 `1:1`、`16:9`、`9:16`、`3:4` 和 `4:3`。尺寸可以写成 `WIDTHxHEIGHT`，例如 `1024x1024`、`1664x928`，也可以使用预设宽高比。

```json
{
  "providers": {
    "modelscope": {
      "apiKey": "${MODELSCOPE_API_KEY}"
    }
  },
  "tools": {
    "imageGeneration": {
      "enabled": true,
      "provider": "modelscope",
      "model": "Qwen/Qwen-Image-2512"
    }
  }
}
```

## 生成文件

生成的图片会保存在当前 nanobot 实例的媒体目录下：

```text
~/.nanobot/media/generated/YYYY-MM-DD/img_<id>.<ext>
~/.nanobot/media/generated/YYYY-MM-DD/img_<id>.json
```

如果配置文件不在默认位置，媒体目录会相对于当前配置文件所在目录确定。

配套的 JSON 文件记录以下信息：

| 字段 | 含义 |
| --- | --- |
| `id` | 生成图片的短 ID，例如 `img_ab12cd34ef56` |
| `path` | 后续编辑时在内部使用的本地图片路径 |
| `mime` | 检测到的图片 MIME 类型 |
| `prompt` | 生成图片时使用的 Prompt |
| `model` | Provider 模型 |
| `provider` | Provider 名称 |
| `source_images` | 编辑时使用的参考图路径 |
| `created_at` | 创建时间戳 |

不要把 Base64 图片内容粘贴进聊天。除非用户明确要求查看调试信息，否则 Agent 应在内部保留本地文件路径，不向用户展示。

## 怎样描述想要的图片

一条好用的图像 Prompt 通常会交代：

- 主体和场景；
- 构图、镜头或版式；
- 风格、氛围、光线和配色；
- 图片上必须出现的准确文字，并用引号标出；
- “保持同一角色”或“保留 Logo”等不能改变的条件。

例如：

```text
A minimal app icon for nanobot: friendly robot head, rounded square, soft blue and white palette, clean vector style, no text
```

编辑图片时，请同时说明哪些内容要改、哪些必须保持不变：

```text
Use the reference image. Keep the same robot and composition, change the palette to warm orange, and add a subtle sunrise background.
```

## 遇到问题时

| 现象 | 请检查 |
| --- | --- |
| 找不到 `generate_image` | 在 **Settings → Capabilities → Image generation** 启用图像生成并保存。手动修改配置时，请重启 Gateway |
| 提示缺少 API Key | 设置 `providers.<provider>.apiKey`；如果使用 `${VAR_NAME}`，请确认 Gateway 进程能读取对应环境变量 |
| 提示 `unsupported image generation provider` | 请使用 `openrouter`、`openai`、`openai_codex`、`custom`、`aihubmix`、`minimax`、`gemini`、`ollama`、`stepfun`、`zhipu` 或 `modelscope` |
| AIHubMix 提示 `Incorrect model ID` | 使用 `model: "gpt-image-2-free"`；nanobot 会在内部将它展开为所需的 `openai/gpt-image-2-free` 模型路径 |
| 生成超时 | 尝试较小或默认的图片尺寸，把 AIHubMix 的 `extraBody.quality` 设为 `"low"`，或者稍后重试 |
| 参考图被拒绝 | 参考图路径必须位于工作区或 nanobot 媒体目录内，而且文件必须是有效图片 |
