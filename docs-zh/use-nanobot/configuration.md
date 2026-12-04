# 配置参考

配置文件：`~/.nanobot/config.json`

这是完整配置参考。如果是第一次安装，请先跟随[快速开始](../getting-started/quick-start.md)。如果正在选择模型，或排查 Provider 与模型不匹配的问题，请先阅读 [Provider 与模型](providers-and-models.md)，需要准确字段和高级选项时再回到这里。

普通本机使用时，优先通过 WebUI 设置：**设置 → 模型**管理模型和凭据，侧栏的**应用 → 聊天平台**引导接入聊天平台，其他设置页面管理内置能力，**应用**管理 CLI App 和 MCP 集成。没有图形控件的字段、无界面部署和配置即代码场景，再直接编辑 `config.json`。

下面的 JSON 示例通常只是要合并进现有配置的片段，不是完整替换文件。想先理解配置、工作区、Gateway、渠道、Session、工具和记忆之间的关系，请阅读[核心概念](concepts.md)。

生成的 `config.json` 使用 `apiKey`、`intervalS` 等 camelCase Key。为了兼容，snake\_case Key 也能被接受；但文档统一采用 camelCase，因为 nanobot 写回磁盘时也使用这种形式。

遇到设置或运行失败时，请先按[故障排查](../advanced/troubleshooting.md)给出的顺序诊断，不要一次修改多个互不相关的配置区域。

> [!NOTE]
> 如果配置文件比当前 Schema 更旧，请运行 `nanobot onboard --refresh`。nanobot 会保留现有值，同时补上缺少的默认字段。

## 按任务阅读配置指南

本页负责完整配置参考。要完成一项具体任务时，先跟随对应的聚焦教程，最后再回来查准确字段和默认值。

| 你要完成什么 | 对应教程 |
| --- | --- |
| 添加 MCP 工具 | [配置 MCP 工具](../guides/configure-mcp-tools.md) |
| 启用网页搜索和网页抓取 | [配置网页搜索](../guides/configure-web-search.md) |
| 配置模型 Fallback | [配置模型 Fallback](../guides/configure-model-fallback.md) |
| 添加 OpenAI 兼容 Provider | [配置 OpenAI 兼容 Provider](../guides/configure-openai-compatible-provider.md) |
| 添加 Langfuse 可观测性 | [配置 Langfuse 可观测性](../guides/configure-langfuse-observability.md) |
| 保护本地 AI Agent | [保护本地 AI Agent](../guides/secure-local-ai-agent.md) |
| 部署 Gateway | [部署 nanobot Gateway](../guides/deploy-nanobot-gateway.md) |

## 快速跳转

| 你想找什么 | 对应章节 |
| --- | --- |
| 不把 Secret 写进 `config.json` | [用环境变量保存 Secret](#environment-variables-for-secrets) |
| 通过环境变量调整进程级行为 | [Runtime 环境变量](#runtime-environment-variables) |
| 追踪模型调用 | [Langfuse 可观测性](#langfuse-observability) |
| 配置凭据和 Endpoint | [Provider](#providers) |
| 命名和切换模型选择 | [模型 Preset](#model-presets) |
| 添加 Fallback 链 | [模型 Fallback](#model-fallbacks) |
| 配置语音转写 | [语音转写设置](#transcription-settings) |
| 调整渠道默认值 | [渠道设置](#channel-settings) |
| 配置本地文件搜索 | [文件搜索](#file-search) |
| 配置网页搜索和抓取 | [网页工具](#web-tools) |
| 启用图像生成 | [图像生成](#image-generation) |
| 添加 MCP Server | [MCP](#mcp-model-context-protocol) |
| 检查 Shell、工作区和 SSRF 安全控制 | [安全](#security) |
| 控制访问与配对 | [配对](#pairing) |
| 调整 Gateway 任务、Session 与工具 | [Gateway 心跳](#gateway-heartbeat)、[自动压缩](#auto-compact)、[统一 Session](#unified-session)、[工具提示最大长度](#tool-hint-max-length) |

## 应该修改哪一处设置

WebUI 没有提供所需选项时，可以从下表中的任务出发。多数高级改动只涉及一个配置区域和一条验证命令。

| 任务 | 先检查这些 Key | 这样验证 | 深入阅读 |
| --- | --- | --- | --- |
| 让模型第一次正常回复 | 在**设置 → 模型**选择 Provider 和模型，填写 API Key 或完成登录，保留默认连接设置 | 在聊天中发送 `Hello!` | [Provider](#providers)、[模型 Preset](#model-presets) |
| 添加 Fallback 模型 | `modelPresets.<fallback>`、`agents.defaults.fallbackModels` | 运行 `nanobot status`，再发起一次普通 Agent Run | [模型 Fallback](#model-fallbacks) |
| 不把 Secret 写进配置文件 | 任意字符串值中的 `${ENV_VAR}` 占位符 | 从设置该变量的同一环境启动 nanobot | [用环境变量保存 Secret](#environment-variables-for-secrets) |
| 打开内置 WebUI | `channels.websocket.enabled`，以及可选的 `channels.websocket.port`、`channels.websocket.tokenIssueSecret` | 运行 `nanobot webui` | [渠道设置](#channel-settings)、[WebSocket 文档](../advanced/websocket.md) |
| 连接一个聊天应用 | `channels.<channel>.enabled`、渠道凭据，以及可选的配对或 `channels.<channel>.allowFrom` | 先运行 `nanobot channels status`，再运行 `nanobot gateway --verbose` | [渠道设置](#channel-settings)、[聊天应用](../getting-started/chat-apps.md) |
| 启用语音转写 | `transcription.enabled`、`transcription.provider`、匹配的 `providers.<name>.apiKey` | 通过已经配置的入口发送或上传一段短语音 | [语音转写设置](#transcription-settings) |
| 启用网页搜索或抓取 | `tools.web.search.*`、`tools.web.fetch.*`，以及可选的 `tools.ssrfWhitelist` | 提问一个需要当前网页信息的问题，必要时查看日志 | [网页工具](#web-tools)、[安全](#security) |
| 启用图像生成 | `tools.imageGeneration.enabled`、`tools.imageGeneration.provider`、`tools.imageGeneration.model` 和匹配的 Provider 凭据 | 在 WebUI 中启用图像生成，再发送一个图像请求 | [图像生成](#image-generation) |
| 通过 MCP 添加外部工具 | `tools.mcpServers.<name>` | 运行 `nanobot gateway --verbose`，检查启动和工具日志 | [MCP](#mcp-model-context-protocol) |
| 收紧工具与网络安全边界 | `tools.restrictToWorkspace`、`tools.exec.sandbox`、`tools.ssrfWhitelist`、`channels.*.allowFrom` | 通过实际准备开放的渠道或 CLI 重跑同一工作流 | [安全](#security)、[配对](#pairing) |
| 调整请求超时或进程并发 | `NANOBOT_STREAM_IDLE_TIMEOUT_S`、`NANOBOT_MAX_CONCURRENT_REQUESTS` | 从同一环境启动 nanobot，查看运行日志 | [Runtime 环境变量](#runtime-environment-variables) |
| 运行多个隔离实例 | 分别设置 `--home`，或明确的 `--config`、`--workspace`；同时运行时使用不同端口 | `--home` 放在子命令前；对 `status`、`agent`、`webui`、`gateway`、`serve` 使用相同实例选择参数 | [运行多个实例](../advanced/multiple-instances.md)、[CLI 命令参考](cli-reference.md) |
| 观察模型调用 | 环境变量 `LANGFUSE_SECRET_KEY`、`LANGFUSE_PUBLIC_KEY`、`LANGFUSE_BASE_URL` | 发起一次模型调用，再查看对应 Langfuse 项目 | [Langfuse 可观测性](#langfuse-observability) |

## 共享网络代理

在**设置 → 高级 → 共享代理**填写一个代理地址，再为需要代理的 Provider、网页访问、渠道或远程 MCP 连接打开**使用代理**。地址由网关访问，因此 `127.0.0.1` 指运行 nanobot 的机器。按设置页提示重启；MCP 连接可在浏览器登录前选择代理。

需要凭据时，展开**身份验证（可选）**，填写用户名和密码，点击**保存**一起应用。其他表单中的**配置代理**也能打开同一个编辑器。界面会遮挡密码，但凭据仍是本地配置中代理 URL 的一部分，应保护该文件。若整个地址使用 `${ENV_VAR}` 引用，应把身份验证信息包含在该变量的 URL 中。

只有打开**使用代理**的功能才采用此地址。关闭开关会保留该功能通常的环境或系统代理行为；打开但没有配置地址时会报错，不会悄悄直连。只使用可信代理，不要公开 URL 中的凭据。

手动配置

```json
{
  "network": { "proxy": "http://127.0.0.1:7890" },
  "providers": { "openai": { "useProxy": true } },
  "tools": {
    "web": { "useProxy": true },
    "mcpServers": {
      "notion": {
        "type": "streamableHttp",
        "url": "https://mcp.notion.com/mcp",
        "auth": "oauth",
        "useProxy": true
      }
    }
  }
}
```

接受 HTTP、HTTPS、SOCKS5 和 SOCKS5H URL；各集成仍受自身传输能力限制。`network.proxy` 支持 `${ENV_VAR}` 引用。

升级时，单一旧代理地址会迁移到 `network.proxy`，原来使用代理的功能会得到 `useProxy: true`。下次正常保存（包括 `nanobot onboard --refresh`）会写入迁移结果。旧配置有多个不同地址时，应在升级前选定一个并显式设置 `network.proxy`，不再支持每个功能独立地址。如果 Discord 的完整地址引用环境变量、凭据另存，应先将它们合为一个完整 URL 环境变量，再让 `network.proxy` 引用它。URL 内的凭据变量引用保存后仍保留。可能降级时，保存前先备份原配置。

旧代理配置导入保留到整个 0.4.x，计划在 0.5.0 移除。在离开此迁移窗口前，请完成并保存共享代理配置。

## 用环境变量保存 Secret

不必把 Secret 直接写进 `config.json`。你可以使用 `${VAR_NAME}` 引用，nanobot 会在启动时从环境变量解析：

```json
{
  "channels": {
    "telegram": { "token": "${TELEGRAM_TOKEN}" },
    "email": {
      "imapPassword": "${IMAP_PASSWORD}",
      "smtpPassword": "${SMTP_PASSWORD}"
    }
  },
  "providers": {
    "groq": { "apiKey": "${GROQ_API_KEY}" }
  }
}
```

`config.json` 中的任意字符串都可以使用 `${VAR_NAME}`。解析只在启动时进行一次，而且结果只保留在内存中，不会写回磁盘。因此，通过 `nanobot onboard` 或 WebUI 编辑配置时，占位符仍会保留。

引用的变量未设置时，nanobot 会立即失败，并报告确切的配置字段和变量名，但不会回显字段值。请使用同一条 `--config` 路径运行 `nanobot status` 来检查问题。

### 更多示例

**MCP Server** — stdio 的 `env` 和 HTTP 的 `headers` 都可以使用：

```json
{
  "tools": {
    "mcpServers": {
      "github": {
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-github"],
        "env": { "GITHUB_PERSONAL_ACCESS_TOKEN": "${GITHUB_TOKEN}" }
      },
      "remote": {
        "url": "https://example.com/mcp/",
        "headers": { "Authorization": "Bearer ${REMOTE_MCP_TOKEN}" }
      }
    }
  }
}
```

**网页搜索 Provider：**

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

### 启动时怎样加载变量

选择适合当前部署的方式即可。nanobot 只在启动时读取 `os.environ`，所以任何能填充进程环境的机制都可以使用。

**systemd** — 在 Service Unit 中通过 `EnvironmentFile=` 加载文件，并确保只有部署用户能读取它：

```ini
# /etc/systemd/system/nanobot.service (excerpt)
[Service]
EnvironmentFile=/home/youruser/nanobot_secrets.env
User=nanobot
ExecStart=...
```

```bash
# /home/youruser/nanobot_secrets.env (mode 600, owned by youruser)
TELEGRAM_TOKEN=your-token-here
IMAP_PASSWORD=your-password-here
```

**Docker** — 把 Env File 传给本地构建的镜像，文件每行一个 `KEY=VALUE`；也可以使用 `-e KEY=value`：

```bash
docker run --rm --env-file=./nanobot.env \
  -v ~/.nanobot:/home/nanobot/.nanobot \
  nanobot agent -m "Hello"
```

**direnv** — 在工作目录中放置 `.envrc`，再运行 `direnv allow`：

```bash
# .envrc (auto-loaded by direnv)
export TELEGRAM_TOKEN=your-token-here
export ANTHROPIC_API_KEY=...
```

**Secret Manager（1Password、Bitwarden、pass）** — 用工具包装进程，让 Secret 只在本次运行期间作为环境变量存在，不写入磁盘：

```bash
# 1Password — references in .env.tpl look like `op://Vault/Item/field`
op run --env-file=.env.tpl -- nanobot agent

# pass (passwordstore.org)
ANTHROPIC_API_KEY="$(pass show api/anthropic)" nanobot agent

# Bitwarden
ANTHROPIC_API_KEY="$(bw get password api/anthropic)" nanobot agent
```

## Runtime 环境变量

下面的变量控制进程级行为。必须在启动 nanobot 的同一终端、Service Unit、容器或 Supervisor 中设置。

### Runtime 控制项

| 变量 | 默认值 | 作用 |
| --- | --- | --- |
| `NANOBOT_MAX_CONCURRENT_REQUESTS` | 不限制 | 入站智能体请求的并发上限。正整数启用限制；未设置、`0` 或负数表示不限制。 |
| `NANOBOT_LLM_TIMEOUT_S` | 不再使用 | 模型调用改用流式空闲超时，不设固定总时长。使用 `NANOBOT_STREAM_IDLE_TIMEOUT_S` 控制停滞请求。 |
| `NANOBOT_STREAM_IDLE_TIMEOUT_S` | `90` | 模型流最长无事件等待秒数，包括 Dream、记忆归档、标题生成和心跳评估。每个事件都会续期，包括推理和工具调用增量。无效或非正值忽略，超过 `3600` 时限制为 3600。 |
| `NANOBOT_OPENAI_COMPAT_TIMEOUT_S` | `120` | 直接非流式 OpenAI 兼容调用的 HTTP 超时秒数；流式调用使用 `NANOBOT_STREAM_IDLE_TIMEOUT_S`。无效或非正值忽略。 |
| `NANOBOT_WORKSPACE_SANDBOX_ENFORCED` | 未设置 | 表示外部工作区 Sandbox 已经生效。真值（`1`、`true`、`yes`、`on`、`enabled`）会使用 `NANOBOT_WORKSPACE_SANDBOX_PROVIDER` 作为标签；其他非假值会直接被视为 Provider 名称。 |
| `NANOBOT_WORKSPACE_SANDBOX_PROVIDER` | `unknown` | 当 `NANOBOT_WORKSPACE_SANDBOX_ENFORCED` 为真时，显示的外部工作区 Sandbox 标签，例如 `macos_app_sandbox` 或 `bwrap`。 |
| `NANOBOT_SANDBOX_ENFORCED` | 未设置 | `NANOBOT_WORKSPACE_SANDBOX_ENFORCED` 的旧版兼容别名。 |
| `NANOBOT_TMUX_SOCKET_DIR` | `${TMPDIR:-/tmp}/nanobot-tmux-sockets` | 内置 `tmux` Skill 脚本使用的 Socket 目录。 |

### 安装、构建与 WebUI 开发

| 变量 | 默认值 | 作用 |
| --- | --- | --- |
| `NANOBOT_BIN_DIR` | `$HOME/.local/bin` | macOS/Linux 上 Installer 放置 Launcher 的目录。 |
| `NANOBOT_VENV` | `$HOME/.nanobot/venv` | Installer Fallback 管理的虚拟环境路径。 |
| `NANOBOT_SKIP_WIZARD` | 未设置 | 设为 `1`，可在一键安装后跳过自动 WebUI 或向导设置。 |
| `NANOBOT_SKIP_WEBUI_BUILD` | 未设置 | 设为 `1`，在软件包构建时跳过打包 WebUI。 |
| `NANOBOT_FORCE_WEBUI_BUILD` | 未设置 | 即使 `nanobot/web/dist/index.html` 已存在，也设为 `1` 强制重新构建内置 WebUI。 |
| `NANOBOT_EXTRAS` | 未设置 | Docker 构建参数，填写逗号分隔的 Python Extra，例如 `bedrock`。 |
| `NANOBOT_CHANNELS` | `whatsapp` | Docker 构建参数，填写逗号分隔、需要预装 Manifest 依赖的渠道。 |
| `NANOBOT_API_URL` | `http://127.0.0.1:8765` | Vite WebUI 开发服务器代理的 Gateway 目标。 |

`NANOBOT_RESTART_*`、`NANOBOT_PATH_*` 等内部变量由 nanobot 自己设置，不属于受支持的用户配置入口。

## Langfuse 可观测性

Langfuse 可以追踪 OpenAI 兼容模型调用和 Codex OAuth 调用。通过环境变量配置，不写进 `config.json`。

请在运行 nanobot 的同一个 Python 环境中安装可选包：

```bash
nanobot plugins enable langfuse
```

启动 `nanobot agent`、`nanobot gateway` 前，设置 Langfuse 凭据：

```bash
export LANGFUSE_SECRET_KEY="sk-lf-..."
export LANGFUSE_PUBLIC_KEY="pk-lf-..."
export LANGFUSE_BASE_URL="https://cloud.langfuse.com"
```

PowerShell：

```powershell
$env:LANGFUSE_SECRET_KEY = "sk-lf-..."
$env:LANGFUSE_PUBLIC_KEY = "pk-lf-..."
$env:LANGFUSE_BASE_URL = "https://cloud.langfuse.com"
```

`LANGFUSE_SECRET_KEY` 已设置且安装了 `langfuse` 时，会为 OpenAI 兼容 Provider 和 Codex OAuth（`openai_codex`）启用追踪。缺少该包时记录警告，模型调用继续，但不产生追踪。

请使用与项目匹配的 Langfuse Region 或自托管 URL。[Langfuse OpenAI SDK 文档](https://langfuse.com/integrations/model-providers/openai-py)使用 `LANGFUSE_BASE_URL` 指定 Cloud Region 和自托管实例。

此配置不覆盖其他原生 Provider 集成。

## Provider

首次设置建议按以下步骤操作：

1. 打开**设置 → 模型 → 新建预设**。
2. 从 **Provider** 选择连接；需要新连接时，选择**添加 Provider**和对应的内置 Provider。
3. 填写 API Key 或完成登录，保留默认连接设置。
4. 选择账户可用的模型并保存，在聊天中选中。
5. 先发送 `Hello!` 确认正常，再考虑高级选项。

内置托管 Provider 通常已有默认服务地址，不必自行寻找 Base URL、指定请求 API 或配置代理。Azure 等服务需要账户专属资源地址时，按表单要求填写。Ollama 和 LM Studio 也有本地默认地址，仅当服务运行在其他位置时才需修改。

自定义地址与 Provider 专用选项

Base URL 是 nanobot 发送模型请求的服务地址。只有公司代理、区域服务或订阅专用地址不同时才修改。优先使用与订阅匹配的内置 Provider；未列出的服务可创建自定义连接，填写地址及所需凭据。仅在服务要求时通过**高级选项**选择请求 API，详见[自定义连接 API](#custom-connection-apis)。

> [!TIP]
>
> - **语音转写**：在**设置 → 能力 → 语音转写**选择 Groq、OpenAI、OpenRouter、小米 MiMo、StepFun、AssemblyAI 或 SiliconFlow。语音消息与 WebUI 麦克风共用设置，运行时默认 Provider 为 Groq。凭据在**设置 → 模型**配置。
> - **MiniMax Coding Plan**：nanobot 社区专属优惠链接：[海外](https://platform.minimax.io/subscribe/coding-plan?code=9txpdXw04g&source=link) · [中国大陆](https://platform.minimaxi.com/subscribe/token-plan?code=GILTJpMTqZ&source=link)
> - **MiniMax（中国大陆）**：如果 API Key 来自 MiniMax 中国大陆平台（minimaxi.com），请在 Minimax Provider 配置中设置 `"apiBase": "https://api.minimaxi.com/v1"`。
> - **MiniMax 思考模式**：`providers.minimaxAnthropic` 是 `reasoningEffort` 和思考模式所用的配置块。MiniMax 通过 Anthropic 兼容 Endpoint 提供这项能力，因此 nanobot 将它作为独立 Provider，不会在通用 OpenAI 兼容 `minimax` Endpoint 上猜测 MiniMax 专用思考参数。它与普通 MiniMax 共用 `MINIMAX_API_KEY`。默认 Anthropic 兼容基础 URL 是 `https://api.minimax.io/anthropic`；中国大陆使用 `https://api.minimaxi.com/anthropic`。
> - **Kimi Coding Plan**：Kimi 专用 Anthropic Messages API Endpoint 请使用 `providers.kimiCoding`，并设置 `provider: "kimi_coding"`。该 Endpoint 要求 Claude 兼容的 `User-Agent`；nanobot 默认发送 `claude-code/0.1.0`。账户要求其他值时，可以通过 `extraHeaders.User-Agent` 覆盖。
> - **火山引擎 / BytePlus Coding Plan**：订阅 Endpoint 使用专用 Provider `volcengineCodingPlan` 或 `byteplusCodingPlan`，与按量计费的 `volcengine` 和 `byteplus` 分开配置。
> - **OpenCode Zen / Go**：`providers.opencode`（Zen 标准名称）、旧别名 `providers.opencodeZen` 和 `providers.opencodeGo` 共用 `OPENCODE_API_KEY`，但路由到不同网关。支持对应服务的 Chat Completions 和 Responses 模型，不支持这些连接上的 Anthropic Messages 模型。
> - **智谱 Coding Plan**：使用智谱 Coding Plan 时，请在 Zhipu Provider 配置中设置 `"apiBase": "https://open.bigmodel.cn/api/coding/paas/v4"`。
> - **阿里云百炼**：内置 `dashscope` 连接默认使用 `https://dashscope.aliyuncs.com/compatible-mode/v1`，使用该服务时不必覆盖地址。
> - **ModelScope**：内置 `modelscope` 连接默认使用 `https://api-inference.modelscope.cn/v1`，使用该服务时不必覆盖地址。
> - **阶跃星辰 Step Plan**：使用 Step Plan 订阅时，在**设置 → 模型**打开 stepfun 连接，将服务地址改为 `https://api.stepfun.ai/step_plan/v1`。支持 `step-3.5-flash`、`step-3.5-flash-2603` 和 `step-router-v1`。
> - **阶跃星辰（中国大陆）**：如果 API Key 来自 stepfun.com，在**设置 → 模型**打开 stepfun 连接，将服务地址改为 `https://api.stepfun.com/v1`。
> - **小米 MiMo 思考模式**：MiMo 模型（例如 `mimo-v2.5-pro`）默认启用思考。将 `agents.defaults.reasoningEffort` 设为 `"none"` 可关闭，设为 `"low"`、`"medium"` 或 `"high"` 则保持开启。省略该字段会保留 Provider 为各模型设定的默认值。
> - **小米 MiMo Token Plan**：使用 MiMo Token Plan 时，请在 Xiaomi MiMo Provider 配置中设置 `"apiBase": "https://token-plan-sgp.xiaomimimo.com/v1"`。
> - **自定义 Provider**：除内置 `custom` 外，`providers` 中的额外 Key 可定义独立连接，例如 `providers.companyProxy.apiBase` 配合 `modelPresets.primary.provider: "companyProxy"`。填写 `apiBase`，按服务要求填写 `apiKey`，通过 `providers.<name>.api` 声明 Chat Completions、Responses 或 Anthropic Messages，详见[自定义连接 API](#custom-connection-apis)。
> - **使用代理**：`providers.<name>.useProxy` 启用[共享网络代理](#shared-network-proxy)。支持 OpenAI 兼容连接、Anthropic Messages、`openai_codex` 和 `xai_grok`；原生 `bedrock`、`azure_openai`、`github_copilot` 不支持此开关。

| Provider | 用途 | 获取 API Key |
| --- | --- | --- |
| `custom` | 自定义 Chat Completions、Responses 或 Anthropic Messages 服务 | — |
| `openrouter` | 托管模型系列的 LLM 网关 + 语音转写（STT 模型） | [openrouter.ai](https://openrouter.ai) |
| `edenai` | Eden AI OpenAI 兼容模型目录的 LLM 网关 | [app.edenai.run](https://app.edenai.run/) |
| `opencode` | LLM 网关（OpenCode Zen 编码 Agent 模型） | [opencode.ai/docs/zen](https://opencode.ai/docs/zen/) |
| `opencode_zen` | LLM 网关（OpenCode Zen 旧版别名） | [opencode.ai/docs/zen](https://opencode.ai/docs/zen/) |
| `opencode_go` | LLM 网关（OpenCode Go 低成本编码模型） | [opencode.ai/docs/go](https://opencode.ai/docs/go/) |
| `huggingface` | LLM（Hugging Face Inference Providers） | [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens) |
| `skywork` | LLM（Skywork / APIFree API 网关） | [apifree.ai](https://www.apifree.ai) |
| `volcengine` | LLM（火山引擎，按量计费） | [Coding Plan](https://www.volcengine.com/activity/codingplan?utm_campaign=nanobot&utm_content=nanobot&utm_medium=devrel&utm_source=OWO&utm_term=nanobot) · [volcengine.com](https://www.volcengine.com) |
| `volcengine_coding_plan` | LLM（火山引擎 Coding Plan 订阅 Endpoint） | [volcengine.com](https://www.volcengine.com/activity/codingplan?utm_campaign=nanobot&utm_content=nanobot&utm_medium=devrel&utm_source=OWO&utm_term=nanobot) |
| `byteplus` | LLM（火山引擎国际版，按量计费） | [Coding Plan](https://www.byteplus.com/en/activity/codingplan?utm_campaign=nanobot&utm_content=nanobot&utm_medium=devrel&utm_source=OWO&utm_term=nanobot) · [byteplus.com](https://www.byteplus.com) |
| `byteplus_coding_plan` | LLM（BytePlus Coding Plan 订阅 Endpoint） | [byteplus.com](https://www.byteplus.com/en/activity/codingplan?utm_campaign=nanobot&utm_content=nanobot&utm_medium=devrel&utm_source=OWO&utm_term=nanobot) |
| `anthropic` | LLM（Claude 直连） | [console.anthropic.com](https://console.anthropic.com) |
| `azure_openai` | LLM（Azure OpenAI） | [portal.azure.com](https://portal.azure.com) |
| `bedrock` | LLM（AWS Bedrock Converse，Claude/Nova/Llama 等） | [aws.amazon.com/bedrock](https://aws.amazon.com/bedrock/) |
| `openai` | LLM + 语音转写（Whisper） | [platform.openai.com](https://platform.openai.com) |
| `assemblyai` | 仅语音转写 | [assemblyai.com](https://www.assemblyai.com/) |
| `deepseek` | LLM（DeepSeek 直连） | [platform.deepseek.com](https://platform.deepseek.com) |
| `groq` | LLM + 语音转写（Whisper，默认） | [console.groq.com](https://console.groq.com) |
| `minimax` | LLM（MiniMax 直连） | [platform.minimaxi.com](https://platform.minimaxi.com) |
| `minimax_anthropic` | LLM（MiniMax Anthropic 兼容 Endpoint，思考模式） | [platform.minimaxi.com](https://platform.minimaxi.com) |
| `gemini` | LLM（Gemini 直连） | [aistudio.google.com](https://aistudio.google.com) |
| `aihubmix` | LLM（可访问多种模型的 API 网关） | [aihubmix.com](https://aihubmix.com) |
| `siliconflow` | LLM（SiliconFlow/硅基流动） | [siliconflow.cn](https://siliconflow.cn) |
| `novita` | LLM（Novita AI OpenAI 兼容网关） | [novita.ai](https://novita.ai) |
| `dashscope` | LLM（Qwen） | [dashscope.console.aliyun.com](https://dashscope.console.aliyun.com) |
| `modelscope` | LLM（ModelScope/魔搭社区）+ 图像生成 | [modelscope.cn](https://modelscope.cn) |
| `moonshot` | LLM（Moonshot/Kimi） | [platform.kimi.com](https://platform.kimi.com?aff=nanobot) |
| `kimi_coding` | LLM（Kimi Coding Plan，Anthropic Messages API） | [platform.kimi.com](https://platform.kimi.com?aff=nanobot) |
| `zhipu` | LLM（智谱 GLM） | [open.bigmodel.cn](https://open.bigmodel.cn) |
| `xiaomi_mimo` | LLM（MiMo） | [platform.xiaomimimo.com](https://platform.xiaomimimo.com) |
| `longcat` | LLM（LongCat） | [longcat.chat](https://longcat.chat/platform/docs/zh/) |
| `ant_ling` | LLM（蚂蚁百灵） | [developer.ant-ling.com](https://developer.ant-ling.com/en/docs/api-reference/openai/) |
| `ollama` | LLM（本地 Ollama） | — |
| `lm_studio` | LLM（本地 LM Studio） | — |
| `atomic_chat` | LLM（本地 [Atomic Chat](https://atomic.chat/)） | — |
| `mistral` | LLM | [docs.mistral.ai](https://docs.mistral.ai/) |
| `stepfun` | LLM（阶跃星辰）+ 语音转写（ASR） | [platform.stepfun.com](https://platform.stepfun.com) |
| `ovms` | LLM（本地 OpenVINO Model Server） | [docs.openvino.ai](https://docs.openvino.ai/2026/model-server/ovms_docs_llm_quickstart.html) |
| `vllm` | LLM（本地任意 OpenAI 兼容服务） | — |
| `nvidia` | LLM（NVIDIA NIM） | [build.nvidia.com](https://build.nvidia.com/) |
| `openai_codex` | LLM（Codex，OAuth） | `nanobot provider login openai-codex --set-main` |
| `xai_grok` | LLM（Grok，OAuth） | `nanobot provider login xai-grok --set-main` |
| `github_copilot` | LLM（GitHub Copilot，OAuth） | `nanobot provider login github-copilot` |
| `qianfan` | LLM（百度千帆） | [cloud.baidu.com](https://cloud.baidu.com/doc/qianfan/s/Hmh4suq26) |

**OpenAI**

未声明 API 时，OpenAI 直连通常使用 Chat Completions，GPT-5/GPT-6/o 系列或显式设置 `reasoningEffort` 的请求使用 Responses。通过 `providers.openai.api` 修改连接默认值，或通过[预设 API 声明](#preset-request-api)为不同模型分别指定：

```json
{
  "providers": {
    "openai": {
      "apiKey": "${OPENAI_API_KEY}",
      "api": { "supportedApis": ["chat_completions"], "preferredApi": "chat_completions" }
    }
  }
}
```

OpenAI 只能使用 `chat_completions`、`responses` 或两者。连接声明决定默认值，显式预设声明优先。省略 `api` 或设为 `null` 表示 Auto。只声明 Responses 不会回退到 Chat Completions；需要允许回退时包含两个 API。

### 模型预设的请求覆盖

在**设置 → 模型**打开预设，再进入**高级选项**。请求头、查询参数和请求体参数可覆盖连接默认值。字段留空或填 `{}` 恢复继承连接设置；这些控件要求主机支持预设请求覆盖。

具名预设和内联备用模型可设置 `extraHeaders`、`extraQuery`、`extraBody`。每个备用模型采用自己的覆盖值，不继承主模型的覆盖值。图像生成使用独立设置。

请求头名称不区分大小写，查询参数和请求体 Key 精确匹配。覆盖请求体中的 Key 会替换它的完整值，包括嵌套对象或数组；`null` 是字面值，不代表删除。随后仍应用各适配器原有的请求组装和工具处理规则。不支持覆盖的适配器会拒绝设置，不会静默忽略。

WebUI 更换 Provider 时会清除预设覆盖，防止凭据跟随到其他地址。未使用覆盖的已有配置无需迁移。旧版本会忽略新预设字段；如果请求依赖这些字段，降级前先移除并调整配置。此设置不修改提示词或工具定义。

`extraBody` 应使用所选 API 接受的字段。`extraBody.tools` 可在 nanobot 函数工具之外添加 Provider 托管工具；Responses 还支持 `extraBody.include` 请求额外输出：

```json
{
  "providers": {
    "openai": {
      "apiKey": "${OPENAI_API_KEY}",
      "api": { "supportedApis": ["responses"], "preferredApi": "responses" },
      "extraBody": {
        "tools": [{ "type": "web_search" }],
        "include": ["web_search_call.action.sources"]
      }
    }
  }
}
```

WebUI 的 OpenAI 网页搜索开关会选择 Responses 并禁用 Chat 回退。该请求中的托管搜索替代本地 `web_search`，`web_fetch` 等其他工具仍保留。

### Responses 对话状态与压缩

使用 Responses API 的 Provider 可以跨对话保留推理上下文，便于执行多步骤任务；支持的 Provider 还能自动压缩长对话。nanobot 会为 OpenAI Responses、OpenAI Codex、Azure OpenAI、DeepSeek V4 和兼容的 GitHub Copilot 模型自动保留 Responses 对话状态。Backend 支持时也会自动进行原生压缩；阈值根据活动模型的上下文窗口与预留输出空间计算，无需额外设置 Provider。

**Azure OpenAI**

`azure_openai` Provider 通过 OpenAI **Responses API**（`/openai/v1/responses`）连接你的 Azure OpenAI Resource。模型名称对应 **Deployment Name**，不是 OpenAI 模型 ID。支持两种身份验证方式。

**方式 1：静态 API Key**（最简单）

```json
{
  "providers": {
    "azure_openai": {
      "apiKey": "${AZURE_OPENAI_API_KEY}",
      "apiBase": "https://my-resource.openai.azure.com"
    }
  },
  "modelPresets": {
    "azure": {
      "provider": "azure_openai",
      "model": "my-gpt-5-deployment"
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "azure"
    }
  }
}
```

**方式 2：通过 `DefaultAzureCredential` 使用 Microsoft Entra ID（Azure AD）**

省略 `apiKey` 或将其留空，即可通过 [`DefaultAzureCredential`](https://learn.microsoft.com/azure/developer/python/sdk/authentication/credential-chains#defaultazurecredential-overview) 使用 Azure 身份。

```json
{
  "providers": {
    "azure_openai": {
      "apiBase": "https://my-resource.openai.azure.com"
    }
  },
  "modelPresets": {
    "azure": {
      "provider": "azure_openai",
      "model": "my-gpt-5-deployment"
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "azure"
    }
  }
}
```

安装可选依赖：

```bash
nanobot plugins enable azure
```

`DefaultAzureCredential` 会按顺序尝试以下身份，并使用第一个成功的结果：

1. **EnvironmentCredential** — 读取 `AZURE_TENANT_ID`、`AZURE_CLIENT_ID`，以及 `AZURE_CLIENT_SECRET` / `AZURE_CLIENT_CERTIFICATE_PATH` / `AZURE_USERNAME` + `AZURE_PASSWORD` 中的一种；
2. **WorkloadIdentityCredential** — 用于 AKS Workload Identity 或 Federated Token（`AZURE_FEDERATED_TOKEN_FILE`）；
3. **ManagedIdentityCredential** — 用于 Azure VM、App Service、Functions、Container Apps 等；
4. **AzureCliCredential** — 使用开发机上 `az login` 获取的 Token；
5. **AzurePowerShellCredential** — 使用 `Connect-AzAccount` 获取的 Token；
6. **AzureDeveloperCliCredential** — 使用 `azd auth login` 获取的 Token；
7. **InteractiveBrowserCredential** — 默认关闭。

最终为请求签名的身份，**必须在 Azure OpenAI Resource 上被分配 `Cognitive Services OpenAI User` RBAC Role** 或更高权限。缺少该 Role 时，第一次请求就会返回 `401` 或 `403`。

> 两种方式都必须设置 `apiBase`，因为它是你的 Azure Resource Endpoint，无法自动推断。如果既没有设置 `apiKey`，也没有安装 `azure-identity`，Provider 会给出明确错误，提示运行 `nanobot plugins enable azure`。

**Skywork / APIFree**

Skywork 使用 APIFree 的 OpenAI 兼容 Agent API Endpoint。配置一次 Provider 后，就可以使用 `skywork-ai/skyclaw-v1` 等 Skywork 模型 ID。

```json
{
  "providers": {
    "skywork": {
      "apiKey": "${SKYWORK_API_KEY}",
      "apiBase": "https://api.apifree.ai/agent/v1"
    }
  },
  "modelPresets": {
    "skywork": {
      "provider": "skywork",
      "model": "skywork-ai/skyclaw-v1",
      "maxTokens": 32768,
      "contextWindowTokens": 131072
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "skywork"
    }
  }
}
```

如果环境使用这个名称保存凭据，也可以让 `apiKey` 引用 `${APIFREE_API_KEY}`。

**AWS Bedrock（Converse API）**

Bedrock 使用原生 `bedrock-runtime` Converse API，因此可以调用 Claude Opus 4.7、Claude Sonnet、Amazon Nova、Meta Llama、Mistral、Qwen 等支持 Converse 的 Bedrock 模型 ID。它支持普通聊天、流式输出、工具调用、工具结果、Token 用量和 Bedrock 错误 Metadata。

这个 Provider 面向 Bedrock 原生 Converse API，不是 Bedrock 的 OpenAI 兼容 `/openai/v1` Endpoint。如果明确要使用 OpenAI 兼容 API Surface，仍然可以为相应 Bedrock 模型使用 `custom`。

先安装 Bedrock 支持：

```bash
nanobot plugins enable bedrock
```

> [!NOTE]
> 如果你在 `boto3` 改为可选依赖之前就配置了 Bedrock，升级后请运行 `nanobot plugins enable bedrock`。否则 Provider 第一次创建 Bedrock Client 时会失败。

**1. 配置凭据**

使用常规 AWS 凭据链：`AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY`、AWS Profile 或 IAM Role。IAM 身份需要以下权限：

```json
{
  "Effect": "Allow",
  "Action": [
    "bedrock:InvokeModel",
    "bedrock:InvokeModelWithResponseStream"
  ],
  "Resource": "*"
}
```

也可以通过 `providers.bedrock.apiKey` 或 `AWS_BEARER_TOKEN_BEDROCK` 环境变量提供 Bedrock API Key。

凭据选项：

- **AWS CLI / Default Profile**：将 `apiKey` 和 `profile` 留空，再运行 `aws configure`，或者提供 `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY`；
- **具名 AWS Profile**：将 `profile` 设为 `~/.aws/config` 或 `~/.aws/credentials` 中的 Profile；
- **IAM Role**：在 EC2/ECS/Lambda 上，将 `apiKey` 和 `profile` 留空，并绑定有 Bedrock 权限的 Role；
- **Bedrock API Key**：设置 `apiKey` 或 `AWS_BEARER_TOKEN_BEDROCK`，`profile` 可以保持 `null`。

**2. 最小配置**

使用 Amazon Nova 等非 Anthropic 模型：

```json
{
  "providers": {
    "bedrock": {
      "region": "us-east-1"
    }
  },
  "modelPresets": {
    "bedrockNova": {
      "provider": "bedrock",
      "model": "bedrock/amazon.nova-lite-v1:0",
      "reasoningEffort": null
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "bedrockNova"
    }
  }
}
```

使用 Bedrock API Key：

```json
{
  "providers": {
    "bedrock": {
      "region": "us-east-1",
      "apiKey": "${AWS_BEARER_TOKEN_BEDROCK}"
    }
  },
  "modelPresets": {
    "bedrockNova": {
      "provider": "bedrock",
      "model": "bedrock/amazon.nova-lite-v1:0",
      "reasoningEffort": null
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "bedrockNova"
    }
  }
}
```

使用具名 AWS Profile：

```json
{
  "providers": {
    "bedrock": {
      "region": "us-east-1",
      "profile": "my-bedrock-profile"
    }
  },
  "modelPresets": {
    "bedrockNova": {
      "provider": "bedrock",
      "model": "bedrock/amazon.nova-lite-v1:0"
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "bedrockNova"
    }
  }
}
```

**3. Claude Opus 4.7 示例**

```json
{
  "providers": {
    "bedrock": {
      "region": "us-east-1"
    }
  },
  "modelPresets": {
    "bedrockClaude": {
      "provider": "bedrock",
      "model": "bedrock/global.anthropic.claude-opus-4-7",
      "reasoningEffort": "medium",
      "maxTokens": 8192
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "bedrockClaude"
    }
  }
}
```

需要区域路由时，请使用 Bedrock Inference ID，例如 `bedrock/us.anthropic.claude-opus-4-7`、`bedrock/eu.anthropic.claude-opus-4-7` 或 `bedrock/jp.anthropic.claude-opus-4-7`。

Claude Opus 4.7 不接受 `temperature`、`top_p` 或 `top_k`；nanobot 会自动为这个模型省略 `temperature`。当 `reasoningEffort` 为 `low`、`medium`、`high`、`max` 或 `adaptive` 时，nanobot 会发送 Bedrock Adaptive Thinking 参数。

Bedrock 上的 Anthropic 模型还可能要求注册 Anthropic Use Case，并受到 Anthropic 支持国家和地区的限制。如果 Claude 因不支持的国家或地区返回 `ValidationException`，可以先用 Amazon Nova 等非 Anthropic Bedrock 模型验证 Provider 配置。

**4. 模型 ID**

在 nanobot 配置中，Bedrock 模型 ID 或 Inference Profile ID 必须带有 `bedrock/` 前缀；调用 AWS 前，nanobot 会移除前缀。

例如：

- `bedrock/amazon.nova-micro-v1:0`
- `bedrock/amazon.nova-lite-v1:0`
- `bedrock/global.anthropic.claude-opus-4-7`
- `bedrock/us.anthropic.claude-opus-4-7`
- `bedrock/openai.gpt-oss-20b-1:0`
- `bedrock/meta.llama...`
- `bedrock/mistral...`

请在 Bedrock Console 中确认准确模型 ID 和 Region 可用性。有些模型要求使用 `us.*`、`eu.*` 或 `global.*` 等 Cross-region Inference Profile ID。

**5. 高级模型字段**

模型专用字段可以通过 `extraBody` 提供；nanobot 会将它合并进 Converse 的 `additionalModelRequestFields`：

```json
{
  "providers": {
    "bedrock": {
      "region": "us-east-1",
      "extraBody": {
        "thinking": {
          "type": "adaptive",
          "effort": "medium",
          "display": "summarized"
        }
      }
    }
  }
}
```

只有使用 VPC Endpoint 或代理等自定义 Bedrock Runtime Endpoint URL 时才需要 `apiBase`；普通 AWS Region 不需要。

当前范围：nanobot 会传入 `messages`、`system`、`inferenceConfig`、`toolConfig` 和 `additionalModelRequestFields`。Bedrock Prompt Management、Guardrail、`serviceTier` 等其他顶层 Converse 选项暂时还没有一等配置字段。

**6. 快速检查**

```bash
# For AWS credential-chain usage:
aws sts get-caller-identity

# For API-key usage:
export AWS_BEARER_TOKEN_BEDROCK="your-bedrock-api-key"
export AWS_REGION="us-east-1"
```

然后运行：

```bash
nanobot agent -m "Reply with one short sentence."
```

**OpenAI Codex（OAuth）**

Codex 使用 OAuth，不使用 API Key，并且需要 ChatGPT Plus 或 Pro 账户。一条命令就可以完成身份验证，并将当前旗舰模型设为活动 Agent 模型：

```bash
nanobot provider login openai-codex --set-main
```

然后运行：

```bash
nanobot agent -m "Hello!"
```

WebUI 模型选择器会从 Codex 在线目录获取当前登录账户可用的模型，以及上下文窗口、推理强度等信息。目录暂时不可用时会保留少量内置模型，不会清空选择器。

可以在 WebUI 的提供商设置中打开 Codex Fast 模式，也可以把以下设置合并进 `config.json`：

```json
{
  "providers": {
    "openaiCodex": {
      "extraBody": {
        "service_tier": "priority"
      }
    }
  }
}
```

开关会发送 Responses API 的 `service_tier: "priority"` 参数，只有支持 Fast 模式的模型和账户才会生效。关闭开关即可恢复标准处理。Fast 模式消耗 Codex Credits 的速度更快，当前规则见 [OpenAI Codex 费率说明](https://help.openai.com/en/articles/20001106)。

代理、远程/无界面登录、模型名称或配置 Key 错误，请查看[故障排查](../advanced/troubleshooting.md#provider-and-model-problems)。

**xAI Grok（OAuth）**

符合条件的 X Premium / Grok 订阅可以在不把 API Key 写进 `config.json` 的情况下使用：

```bash
nanobot provider login xai-grok --set-main
nanobot agent -m "Hello from Grok."
```

默认模型为 `xai-grok/grok-4.6`，上下文窗口为 500,000 Token。Provider 读取并缓存 xAI 在线模型目录，同时用于 WebUI 选择和运行时能力判断。新模型可自动出现；读取失败时保留最近成功目录或内置备用目录。只有模型声明支持时才加入托管的 `x_search`，其他模型照常运行。搜索在 xAI Responses API 内执行，引用以内联链接返回。X Search 默认启用，可通过 WebUI 开关或 `providers.xaiGrok.extraBody.tools: []` 关闭。

这是 xAI 订阅 OAuth，不是 X Developer OAuth。nanobot 遵循 [Grok Build](https://github.com/xai-org/grok-build/blob/main/crates/codegen/xai-grok-pager/docs/user-guide/02-authentication.md) 的公开 OAuth 客户端契约。浏览器流程使用随机回环回调和 PKCE。Token 保存在当前实例的 `auth/xai.json`（默认 `~/.nanobot/auth/xai.json`），不与 Grok Build 共用，避免刷新 Token 轮换相互影响。

需要共享代理时，在登录前保存代理地址并为 xAI 启用：

```json
{
  "network": { "proxy": "http://127.0.0.1:7890" },
  "providers": {
    "xaiGrok": { "useProxy": true }
  }
}
```

该 Proxy 会用于 OAuth Discovery、Token 交换/刷新、模型目录查询和订阅模型请求。由于集成依赖 xAI 公开的 Grok Build 客户端契约，上游契约变化时可能需要更新 nanobot。

**GitHub Copilot（OAuth）**

GitHub Copilot 使用 OAuth，不使用 API Key。需要一个已经配置[可用方案](https://github.com/features/copilot/plans)的 GitHub 账户。`config.json` 不需要 `providers.github_copilot` 配置块；`nanobot provider login` 会把 OAuth Session 保存到配置文件以外的位置。

登录后 WebUI 在线读取该账户的 Copilot 模型目录，只显示 nanobot 当前 Chat Completions 或 Responses 传输可调用的模型。

使用 GitHub Enterprise 或 Copilot for Business 时，请在登录前设置需要的 Endpoint 覆盖项：

```bash
export NANOBOT_GITHUB_COPILOT_CLIENT_ID="your-enterprise-client-id"
export NANOBOT_GITHUB_DEVICE_CODE_URL="https://ghe.example/login/device/code"
export NANOBOT_GITHUB_ACCESS_TOKEN_URL="https://ghe.example/login/oauth/access_token"
export NANOBOT_GITHUB_USER_URL="https://api.ghe.example/user"
export NANOBOT_COPILOT_TOKEN_URL="https://api.ghe.example/copilot_internal/v2/token"
export NANOBOT_COPILOT_BASE_URL="https://copilot-api.ghe.example"
```

**1. 登录：**

```bash
nanobot provider login github-copilot
```

**2. 设置模型**（合并进 `~/.nanobot/config.json`）：

```json
{
  "modelPresets": {
    "copilot": {
      "provider": "github_copilot",
      "model": "github-copilot/gpt-4.1"
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "copilot"
    }
  }
}
```

**3. 聊天：**

```bash
nanobot agent -m "Hello!"

# Target a specific workspace/config locally
nanobot agent -c ~/.nanobot-telegram/config.json -m "Hello!"

# One-off workspace override on top of that config
nanobot agent -c ~/.nanobot-telegram/config.json -w /tmp/nanobot-telegram-test -m "Hello!"
```

> Docker 用户进行交互式 OAuth 登录时，请使用 `docker run -it`。

**OpenCode Zen / Go**

OpenCode Zen 和 OpenCode Go 通过 nanobot 内置的 OpenAI 兼容 Provider 流程接入。两者共用 `OPENCODE_API_KEY` 环境变量，但使用不同的 Provider Key 和默认基础 URL：

| Provider | 默认 API Base | nanobot 接受的模型前缀 |
| --- | --- | --- |
| `opencode` | `https://opencode.ai/zen/v1` | `opencode/<model-id>` |
| `opencode_zen` | `https://opencode.ai/zen/v1` | `opencode/<model-id>` |
| `opencode_go` | `https://opencode.ai/zen/go/v1` | `opencode-go/<model-id>` |

OpenCode Zen：

```json
{
  "providers": {
    "opencode": {
      "apiKey": "${OPENCODE_API_KEY}"
    }
  },
  "modelPresets": {
    "opencodeZen": {
      "provider": "opencode",
      "model": "opencode/deepseek-v4-pro"
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "opencodeZen"
    }
  }
}
```

为了兼容现有配置，`providers.opencodeZen` 和 `provider: "opencode_zen"` 仍可使用。

OpenCode Go：

```json
{
  "providers": {
    "opencodeGo": {
      "apiKey": "${OPENCODE_API_KEY}"
    }
  },
  "modelPresets": {
    "opencodeGo": {
      "provider": "opencode_go",
      "model": "opencode-go/deepseek-v4-flash"
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "opencodeGo"
    }
  }
}
```

选择对应 Zen 或 Go 服务支持的 Chat Completions 或 Responses 模型。Auto 为 OpenCode Go 的 `muse-spark-1.2-contributor`、`muse-spark-1.3-contributor` 使用 Responses，其他模型默认 Chat Completions。只有服务支持时才为其他模型显式选择 Responses；这些连接不支持 Anthropic Messages。可以保留 `opencode/...`、`opencode-go/...` 前缀，发送前会移除。

**LongCat（OpenAI 兼容）**

LongCat 通过 nanobot 内置的 OpenAI 兼容 Provider 流程接入。默认 API Base 已经指向 `https://api.longcat.chat/openai/v1`，所以通常只需设置 `apiKey`。

```json
{
  "providers": {
    "longcat": {
      "apiKey": "${LONGCAT_API_KEY}"
    }
  },
  "modelPresets": {
    "longcat": {
      "provider": "longcat",
      "model": "LongCat-2.0-Preview",
      "maxTokens": 8192,
      "contextWindowTokens": 1048576
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "longcat"
    }
  }
}
```

当前 LongCat API 文档把 `LongCat-2.0-Preview` 列为受支持模型。较早的 `LongCat-Flash-*` 模型已由 LongCat 于 2026-05-29 停用。

**小米 MiMo**

模型名称包含 `mimo` 时，`xiaomi_mimo` Provider 会自动识别小米 MiMo 模型。默认 API Base 为 `https://api.xiaomimimo.com/v1`。

> **Token Plan**：如果使用 MiMo Token Plan，请用专用 Endpoint 覆盖 `apiBase`：
>
> ```json
> {
>   "providers": {
>     "xiaomi_mimo": {
>       "apiKey": "${XIAOMIMIMO_API_KEY}",
>       "apiBase": "https://token-plan-sgp.xiaomimimo.com/v1"
>     }
>   },
>   "modelPresets": {
>     "mimo": {
>       "provider": "xiaomi_mimo",
>       "model": "xiaomi/mimo-v2.5-pro"
>     }
>   },
>   "agents": {
>     "defaults": {
>       "modelPreset": "mimo"
>     }
>   }
> }
> ```
>
> 请使用 MiMo Token Plan Console 提供的模型 ID 和 API Key，并到 MiMo 平台确认当前最新支持的模型名称。

**阶跃星辰 Step Plan（订阅）**

Step Plan 是阶跃星辰面向高频 AI 开发者的订阅服务。使用 Step Plan 时，请在现有 `stepfun` Provider 配置中覆盖 `apiBase`，指向专用 Step Plan Endpoint。

```json
{
  "providers": {
    "stepfun": {
      "apiKey": "${STEPFUN_API_KEY}",
      "apiBase": "https://api.stepfun.ai/step_plan/v1"
    }
  },
  "modelPresets": {
    "stepfun": {
      "provider": "stepfun",
      "model": "step-3.5-flash"
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "stepfun"
    }
  }
}
```

支持的模型包括 `step-3.5-flash`、`step-3.5-flash-2603` 和 `step-router-v1`。

**蚂蚁百灵（OpenAI 兼容）**

蚂蚁百灵通过 nanobot 内置的 OpenAI 兼容 Provider 流程接入。默认 API Base 指向 `https://api.ant-ling.com/v1`，所以通常只需设置 `apiKey`。

```json
{
  "providers": {
    "antLing": {
      "apiKey": "${ANT_LING_API_KEY}"
    }
  },
  "modelPresets": {
    "antLing": {
      "provider": "ant_ling",
      "model": "Ling-2.6-flash"
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "antLing"
    }
  }
}
```

官方 OpenAI 兼容模型名称包括 `Ling-2.6-1T`、`Ling-2.6-flash`、`Ling-2.5-1T`、`Ling-1T`、`Ring-2.5-1T` 和 `Ring-1T`。

**自定义 Provider（任意 OpenAI 兼容 API）**

可以直接连接任何 OpenAI 兼容 Endpoint，包括 llama.cpp、Together AI、Fireworks、Azure OpenAI 或任意自托管服务。模型名称会保持原样传递。

```json
{
  "providers": {
    "custom": {
      "apiKey": "your-api-key",
      "apiBase": "https://api.your-provider.com/v1"
    }
  },
  "modelPresets": {
    "custom": {
      "provider": "custom",
      "model": "your-model-name"
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "custom"
    }
  }
}
```

> 本地服务不需要身份验证时，把 `apiKey` 设为 `null`。
>
> 自定义连接未声明 API 时默认使用 Chat Completions。仅支持 Responses 的地址设置 `providers.custom.api.supportedApis: ["responses"]`；Anthropic 兼容地址使用 `["anthropic_messages"]`。具名自定义 Provider 支持相同声明。原生 Anthropic 凭据和代理也可使用 `providers.anthropic`。详见[自定义连接 API](#custom-connection-apis)。

有些 OpenAI 兼容网关支持 vLLM Guided Decoding、本地 Sampling Control 等请求 Body 扩展。请把它们放在 `extraBody` 下；nanobot 会在 Provider 默认值之后，将其合并进 Chat Completions 请求 Body：

```json
{
  "providers": {
    "custom": {
      "apiKey": "your-api-key",
      "apiBase": "https://api.your-provider.com/v1",
      "extraBody": {
        "repetition_penalty": 1.15,
        "chat_template_kwargs": {
          "enable_thinking": false
        }
      }
    }
  }
}
```

如果自定义 OpenAI 兼容 Endpoint 提供了 Provider 专用思考开关，请设置 `thinkingStyle`，这样 nanobot 才能把 `reasoningEffort` 转换为正确的请求 Body。支持 `thinking_type`（`{"thinking":{"type":"enabled"}}`）、`enable_thinking`（`{"enable_thinking": true}`）和 `reasoning_split`（`{"reasoning_split": true}`）：

```json
{
  "providers": {
    "companyProxy": {
      "apiKey": "${COMPANY_PROXY_API_KEY}",
      "apiBase": "https://api.your-provider.com/v1",
      "thinkingStyle": "enable_thinking"
    }
  },
  "modelPresets": {
    "company": {
      "provider": "companyProxy",
      "model": "served-model-name",
      "reasoningEffort": "high"
    }
  }
}
```

除非 Endpoint 文档明确说明使用以上 Wire Format 之一，否则不要设置 `thinkingStyle`。`extraBody` 仍然最后应用，因此高级用户可以覆盖生成的值。

**Ollama（本地）**

先通过 Ollama 运行本地模型，再把它加入配置：

**1. 启动 Ollama**（示例）：

```bash
ollama run llama3.2
```

**2. 加入配置**（这是片段，请合并进 `~/.nanobot/config.json`）：

```json
{
  "providers": {
    "ollama": {
      "apiBase": "http://localhost:11434"
    }
  },
  "modelPresets": {
    "ollama": {
      "provider": "ollama",
      "model": "llama3.2"
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "ollama"
    }
  }
}
```

> 配置了 `providers.ollama.apiBase` 后，`provider: "auto"` 也能工作；但在 Preset 中固定 `"provider": "ollama"` 最清楚。

**LM Studio（本地）**

[LM Studio](https://lmstudio.ai/) 提供本地 OpenAI 兼容服务，用于运行 LLM。先通过 LM Studio UI 下载模型，再启动本地服务。

**1. 启动 LM Studio 服务：**

- 启动 LM Studio；
- 打开 “Local Server” 标签；
- 加载模型，例如 Llama、Mistral 或 Qwen；
- 单击 “Start Server”，默认端口为 1234。

**2. 加入配置**（这是片段，请合并进 `~/.nanobot/config.json`）：

```json
{
  "providers": {
    "lm_studio": {
      "apiKey": null,
      "apiBase": "http://localhost:1234/v1"
    }
  },
  "modelPresets": {
    "lmStudio": {
      "provider": "lm_studio",
      "model": "local-model"
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "lmStudio"
    }
  }
}
```

> \*\*注意：\*\*LM Studio 在本地运行且不要求身份验证，因此请把 `apiKey` 设为 `null`。模型名称必须与 LM Studio UI 中显示的一致。配置了 `providers.lm_studio.apiBase` 后，`provider: "auto"` 也能工作；但在 Preset 中固定 `"provider": "lm_studio"` 最清楚。

**Atomic Chat（本地）**

[Atomic Chat](https://atomic.chat/) 是一款 Local-first 桌面应用，提供 **OpenAI 兼容** HTTP API，默认地址为 `http://localhost:1337/v1`。如果想让 nanobot 使用自己机器上的模型，而不是托管 API Provider，可以采用这个设置。

**1. 启动 Atomic Chat**

- 在机器上安装 [Atomic Chat](https://atomic.chat/)；
- 打开 Atomic Chat，下载模型，并让应用保持运行。本地 API 默认开启；
- 复制本地 API 暴露的模型 ID。例如，`Qwen 3 32B` 对应的模型 ID 可能是 `qwen3-32b`。

**2. 加入配置**（这是片段，请合并进 `~/.nanobot/config.json`）：

```json
{
  "providers": {
    "atomic_chat": {
      "apiKey": null,
      "apiBase": "http://localhost:1337/v1"
    }
  },
  "modelPresets": {
    "atomic": {
      "provider": "atomic_chat",
      "model": "qwen3-32b"
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "atomic"
    }
  }
}
```

> \*\*注意：\*\*请把 `qwen3-32b` 换成 Atomic Chat 提供的模型 ID。Atomic Chat 服务不要求 Key 时，将 `apiKey` 设为 `null`；如果要求，请把 `apiKey` 或 `ATOMIC_CHAT_API_KEY` 环境变量设为 Atomic Chat 指定的值。

> 配置了 `providers.atomic_chat.apiBase` 后，`provider: "auto"` 也能工作；但在 Preset 中固定 `"provider": "atomic_chat"` 最清楚。

**OpenVINO Model Server（本地 / OpenAI 兼容）**

通过 [OpenVINO Model Server](https://docs.openvino.ai/2026/model-server/ovms_docs_llm_quickstart.html)，可以在 Intel GPU 上本地运行 LLM。OVMS 在 `/v3` 提供 OpenAI 兼容 API。

> 需要 Docker，以及可以访问 Driver（`/dev/dri`）的 Intel GPU。

**1. 拉取模型**（示例）：

```bash
mkdir -p ov/models && cd ov

docker run -d \
  --rm \
  --user $(id -u):$(id -g) \
  -v $(pwd)/models:/models \
  openvino/model_server:latest-gpu \
  --pull \
  --model_name openai/gpt-oss-20b \
  --model_repository_path /models \
  --source_model OpenVINO/gpt-oss-20b-int4-ov \
  --task text_generation \
  --tool_parser gptoss \
  --reasoning_parser gptoss \
  --enable_prefix_caching true \
  --target_device GPU
```

> 这一步会下载模型权重。请等待容器完成后再继续。

**2. 启动服务**（示例）：

```bash
docker run -d \
  --rm \
  --name ovms \
  --user $(id -u):$(id -g) \
  -p 8000:8000 \
  -v $(pwd)/models:/models \
  --device /dev/dri \
  --group-add=$(stat -c "%g" /dev/dri/render* | head -n 1) \
  openvino/model_server:latest-gpu \
  --rest_port 8000 \
  --model_name openai/gpt-oss-20b \
  --model_repository_path /models \
  --source_model OpenVINO/gpt-oss-20b-int4-ov \
  --task text_generation \
  --tool_parser gptoss \
  --reasoning_parser gptoss \
  --enable_prefix_caching true \
  --target_device GPU
```

**3. 加入配置**（这是片段，请合并进 `~/.nanobot/config.json`）：

```json
{
  "providers": {
    "ovms": {
      "apiBase": "http://localhost:8000/v3"
    }
  },
  "modelPresets": {
    "ovms": {
      "provider": "ovms",
      "model": "openai/gpt-oss-20b"
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "ovms"
    }
  }
}
```

> OVMS 是本地服务，不需要 API Key。它支持工具调用（`--tool_parser gptoss`）、推理（`--reasoning_parser gptoss`）和流式输出。更多信息请查看 [OVMS 官方文档](https://docs.openvino.ai/2026/model-server/ovms_docs_llm_quickstart.html)。

**vLLM（本地 / OpenAI 兼容）**

先通过 vLLM 或任意 OpenAI 兼容服务运行自己的模型，再把它加入配置：

**1. 启动服务**（示例）：

```bash
vllm serve meta-llama/Llama-3.1-8B-Instruct --port 8000
```

**2. 加入配置**（这是片段，请合并进 `~/.nanobot/config.json`）：

*Provider（本地服务请把 API Key 设为 null）：*

```json
{
  "providers": {
    "vllm": {
      "apiKey": null,
      "apiBase": "http://localhost:8000/v1"
    }
  }
}
```

*模型 Preset：*

```json
{
  "modelPresets": {
    "vllm": {
      "provider": "vllm",
      "model": "meta-llama/Llama-3.1-8B-Instruct"
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "vllm"
    }
  }
}
```

如何添加新 Provider 的贡献者说明，请查看 [`development.md`](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/docs/development.md#adding-an-llm-provider)。

## 模型 Preset

打开**设置 → 模型 → 新建预设**，填写唯一名称，选择 Provider 和模型后保存。生成参数和请求 API 在**高级选项**中设置；保存后在聊天输入框选中。

每个模型预设的 `supportsImages` 默认为 `true`，包括隐式默认预设和内联备用预设。纯文本连接可设为 `false`，或在模型预设里关闭图像输入。遇到含图请求时，nanobot 会跳过明确不支持图片的预设，其余预设保持原顺序。纯文本请求不改变顺序。

模型 Preset 可以为一套完整模型配置命名，并通过 `/model <preset>` 为每个 Session 选择。推荐用它配置模型，因为同一个名称可以复用于新 Session 默认值、聊天命令切换和 Fallback 链。

浏览器设置步骤见[配置模型](../getting-started/quick-start.md#2-configure-your-model)。WebUI 接受 `32k`、`1m` 等 Token 简写，JSON 中使用整数。

现有配置无需修改。直接写在 `agents.defaults` 下的 `model`、`provider`、`maxTokens`、`contextWindowTokens`、`temperature` 和 `reasoningEffort` 仍会组成隐式 `default` Preset。新配置建议使用顶层 `modelPresets`，再通过 `agents.defaults.modelPreset` 选择。

```json
{
  "modelPresets": {
    "fast": {
      "model": "gpt-4.1-mini",
      "provider": "openai",
      "maxTokens": 4096,
      "contextWindowTokens": 128000,
      "temperature": 0.2,
      "reasoningEffort": "low"
    },
    "deep": {
      "model": "claude-opus-4-5",
      "provider": "anthropic",
      "maxTokens": 8192,
      "contextWindowTokens": 200000,
      "reasoningEffort": "high"
    },
    "localSmall": {
      "model": "llama3.2",
      "provider": "ollama",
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

`modelPresets` 是顶层对象。每个 Key（`fast`、`deep`、`coding` 等）都是该 Preset 唯一的规范名称：界面显示它，`/model <name>` 使用它，默认值、Fallback、Session 和 Dream 也引用它。新增或重命名的名称忽略大小写后必须唯一；旧版接受的现有 Key 仍可加载，避免升级时无法启动。

旧配置可能仍在 Preset 中包含 `label`。加载时会为兼容而接受，但该值会被忽略；对象 Key 始终是规范名称。每个 Preset 支持：

| 字段 | 作用 |
| --- | --- |
| `model` | 当前 Preset 使用的模型名称。 |
| `provider` | Provider 名称；也可使用 `"auto"` 自动检测。 |
| `maxTokens` | 最大 Completion/输出 Token 数。 |
| `contextWindowTokens` | 构建 Prompt 和决定整理时使用的上下文窗口大小。 |
| `temperature` | Sampling Temperature。 |
| `reasoningEffort` | 可选的推理或思考设置；不同 Provider 的支持情况不同。 |
| `api` | 可选，声明此模型在当前地址支持的 API 及首选 API。 |

`default` 是保留名称，始终表示由直接 `agents.defaults.*` 字段组成的隐式 Preset；不要定义 `modelPresets.default`。现有配置需要切回这些直接字段时，请使用 `/model default`。

通过 `agents.defaults.modelPreset` 选择尚未保存模型选择的 Session 所跟随的 Preset。`modelPreset` 为 `null` 或省略时，这些 Session 会跟随直接 `agents.defaults.*` 字段组成的隐式 `default` Preset。`/model <preset>` 会把覆盖项保存在当前 Session 中，使后续 Turn 在进程重启后仍使用该 Preset；其它 Session 不受影响。该命令不会把选择写回 `config.json`。

### 自定义连接 API

自定义 Provider 默认使用 Chat Completions。如果服务要求其他协议，打开 WebUI 连接编辑器的**高级选项**。在**支持的 API**中选择服务接受的协议，再通过**默认 API**决定 Auto 预设使用哪一个。悬停、聚焦或轻触设置标签可以查看说明。没有声明的已有连接，在修改这些控件前保留原有行为。

手动配置

为内置 `custom` 或具名自定义 Provider 设置 `providers.<name>.api`：

```json
{
  "providers": {
    "companyProxy": {
      "apiBase": "https://gateway.example.com",
      "apiKey": "${COMPANY_API_KEY}",
      "api": {
        "supportedApis": ["responses", "anthropic_messages"],
        "preferredApi": "anthropic_messages"
      }
    }
  }
}
```

`supportedApis` 至少包含 `chat_completions`、`responses`、`anthropic_messages` 中的一项。`preferredApi` 必须属于该列表，省略时默认第一项。Auto 预设继承此默认值；显式预设只能选择连接支持的协议。删除某个协议前，先修改仍在使用它的显式预设。

### 旧版 OpenAI API 选择迁移

旧 OpenAI API 选择器的迁移窗口为 0.4.0–0.4.1。请在继续升级前保存当前 `api` 格式，并替换 `NANOBOT_PROVIDERS__OPENAI__API_TYPE` / `NANOBOT_PROVIDERS__OPENAI__APITYPE`。

备注

0.4.1 是最后一个会自动转换旧版 OpenAI 选择器的版本。升级到不再自动转换的版本之前，请先完成[迁移步骤](../advanced/updating.md#before-upgrading-from-041)。

旧配置使用 `providers.openai.apiType` 或 `api_type` 时，继续升级前先用支持迁移的版本保存配置。保存会替换为 `api`：`chat_completions` 或 `responses` 变成单协议声明，`auto` 保持自动选择。两个字段同时存在时，以 `api` 为准，包括 `api: null`。

迁移也接受 `NANOBOT_PROVIDERS__OPENAI__API_TYPE` 和 `NANOBOT_PROVIDERS__OPENAI__APITYPE` 环境变量。

首次包含迁移的版本及紧随其后的一个版本接受旧字段；第三个版本将要求当前 `api` 格式。

### 预设请求 API

除非服务要求特定协议，否则保持 **Auto**。需要修改时，打开**设置 → 模型 → 某个预设 → 高级选项 → API 连接**，从可用项中选择 **Responses**、**Chat Completions** 或 **Anthropic Messages**。悬停、聚焦或轻触标签可查看说明。凭据和地址仍保存在 Provider；共享同一连接的两个预设可以选用不同 API。

例如 **Auto (Responses)** 表示当前 Provider、模型及推理设置下的默认协议。已配置连接默认值时会优先使用；否则自定义 Provider 使用 Chat Completions，内置 Provider 按已知模型规则选择，GitHub Copilot 参考账户模型信息。Auto 不会探测第三方服务是否支持某个 API。无法预览时仅显示 **Auto**。

选择 Responses 后，可以打开**不支持 Responses 时尝试 Chat Completions**，默认关闭。仅当服务以两种 API 提供同一个模型时启用。Auto 标签显示默认偏好，不代表允许回退后最终请求仍使用该 API。

手动配置

```json
{
  "modelPresets": {
    "gatewayReasoning": {
      "provider": "companyProxy",
      "model": "gpt-6-luna",
      "reasoningEffort": "high",
      "api": {
        "supportedApis": ["responses"],
        "preferredApi": "responses"
      }
    },
    "gatewayClaude": {
      "provider": "companyProxy",
      "model": "claude-sonnet-4-6",
      "api": {
        "supportedApis": ["anthropic_messages"],
        "preferredApi": "anthropic_messages"
      }
    }
  }
}
```

`supportedApis` 至少包含一种支持的协议，`preferredApi` 必须属于列表，省略时使用第一项。不写 `api` 或设为 `null` 表示 Auto。显式预设声明覆盖 OpenAI 连接默认值；自定义连接的预设必须限定在连接声明的协议范围内。

仅声明 Responses 时，绝不会回退到 Chat Completions。要允许 Responses 兼容性错误触发 Chat 回退，需同时包含 `responses` 与 `chat_completions`，并指定 `preferredApi: "responses"`。其他错误不会触发该 API 回退。预设允许时，Provider 托管搜索使用 Responses。

只有明确拒绝 Responses API、Responses 专用参数或 `input_image` 时才允许 API 回退。参数值错误、会话状态缺失、认证失败、限流和服务器错误都不会触发回退，也不会计入临时绕过 Responses 的次数。服务商明确拒绝原生压缩字段或输入类型时，才会为当前服务商实例停用该能力；阈值不合法等请求错误不会停用它。OpenAI 和 Azure 对不支持的压缩字段仅允许移除后重试一次，校验错误则需修正。Codex 为满足输入预算所必需的压缩必须成功后才能继续。

预设中应单独声明 `anthropic_messages`。请求使用同一连接配置发送至 `/v1/messages`，`apiBase` 可带结尾 `/v1`。不支持 Anthropic Messages 与 OpenAI 格式之间自动 API 回退，需要时使用独立的[备用模型预设](#model-fallbacks)。

OpenAI Codex、xAI Grok 订阅和 Azure OpenAI 使用 Responses，Anthropic 使用 Messages，Bedrock 使用 Converse。这些连接显示固定协议名称，不提供选择器。为自定义服务选择 Responses 不会启用 OpenAI 原生[上下文压缩](#responses-state-and-compaction)。

**高级选项**在独立对话框打开，关闭后返回预设编辑器。更换模型或 Provider 会将 API 选择重置为 Auto，除非同一次更新提供新声明。备用预设各自保留 API 设置。转换为具名预设时，会保留已有的 `agents.defaults.api` 和内联备用模型 `api`。

### 模型 Fallback

在**设置 → 模型**中创建主预设和备用预设，启用后排序。第一个启用的预设为主模型，后面的依次作为备用。依赖自动切换前，先逐一保存并测试。

`agents.defaults.fallbackModels` 为当前模型配置定义一条有序的 Failover 链。主模型仍由 `agents.defaults.modelPreset` 选择；旧配置则使用直接 `agents.defaults.*` 字段组成的隐式 `default` Preset。

每个 Fallback 候选项可以是：

- `modelPresets` 中的 Preset 名称，例如 `"deep"`。这是推荐形式，会使用该 Preset 完整的模型、Provider、生成参数和上下文窗口配置；
- 至少包含 `provider` 和 `model` 的内联 Fallback 对象。`maxTokens`、`contextWindowTokens`、`temperature` 省略时会继承活动主配置。`reasoningEffort` 不会继承；省略表示不为该 Fallback 开启推理，支持推理的模型需要明确设置。

使用 Preset 的 Fallback 链：

```json
{
  "modelPresets": {
    "fast": {
      "model": "gpt-4.1-mini",
      "provider": "openai",
      "maxTokens": 4096,
      "contextWindowTokens": 128000,
      "temperature": 0.2
    },
    "deep": {
      "model": "claude-opus-4-5",
      "provider": "anthropic",
      "maxTokens": 8192,
      "contextWindowTokens": 200000,
      "reasoningEffort": "high"
    },
    "localSmall": {
      "model": "llama3.2",
      "provider": "ollama",
      "maxTokens": 4096,
      "contextWindowTokens": 32768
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

字符串条目是 Preset 名称，不是原始模型名称。在上面的例子中，`"deep"` 表示 `modelPresets.deep`；nanobot 不会把它解释成 Provider 模型 ID。修改 Preset 会同时更新 `/model <preset>` 切换结果，以及所有引用它的 Fallback 链。

使用内联 Fallback 对象：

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

只有某个 Fallback 不值得命名成可复用 Preset 时，才使用内联对象。`fallbackModels` 属于 `agents.defaults`，不要放进单个 `modelPresets` 条目。

正常情况下，只有主 Provider 在尚未流式输出任何答案文本前，返回可 Fallback 的模型或 Provider 错误时，才会触发 Failover。Stream Stall Timeout 是恢复例外：Provider 已经输出部分答案后停滞时，nanobot 会关闭当前 Stream Segment，并在新 Segment 中重试或 Failover。常见触发情况包括超时、连接错误、5xx 服务端错误、429 限流、过载、无效或过期凭据等身份验证/权限失败，以及额度或余额耗尽。请求格式错误、内容过滤/拒绝、上下文长度或消息格式错误不会触发。

如果 Fallback 候选项使用更小的 `contextWindowTokens`，nanobot 会按活动链中的最小窗口构建上下文，保证每个候选模型都能收到同一份 Prompt。

## 语音转写设置

打开**设置 → 能力 → 语音转写**，启用后选择 Provider 和模型，在**高级选项**设置语言或录音限制。缺少的凭据在**设置 → 模型**中添加，保存并按提示重启。

语音转写是一项共享能力，既用于聊天渠道中的语音消息，也用于 WebUI 麦克风输入。渠道语音消息会在进入 Agent 前自动转写；WebUI 麦克风输入会先转成 Composer 中的文字，让你确认和编辑后再发送。

请在顶层 `transcription` 配置块中设置：

```json
{
  "transcription": {
    "enabled": true,
    "provider": "groq",
    "model": null,
    "language": null,
    "maxDurationSec": 120,
    "maxUploadMb": 25
  }
}
```

| 设置 | 默认值 | 作用 |
| --- | --- | --- |
| `enabled` | `true` | 为聊天渠道语音消息和 WebUI 麦克风输入启用语音转写。 |
| `provider` | `"groq"` | 转写后端：`"groq"`、`"openai"`、`"openrouter"`、`"xiaomi_mimo"`、`"stepfun"`、`"assemblyai"` 或 `"siliconflow"`。 |
| `model` | Provider 默认值 | 可覆盖转写模型。Groq 默认 `whisper-large-v3`，OpenAI 默认 `whisper-1`，OpenRouter 默认 `openai/whisper-1`，小米 MiMo 默认 `mimo-v2.5-asr`，StepFun 默认 `stepaudio-2.5-asr`，AssemblyAI 默认 `universal-3-pro,universal-2`，SiliconFlow 默认 `FunAudioLLM/SenseVoiceSmall`。OpenRouter 只接受语音转文本模型，例如 `nvidia/parakeet-tdt-0.6b-v3`、`openai/whisper-1`、`openai/gpt-4o-transcribe`，不接受聊天 LLM。AssemblyAI 支持逗号分隔的备用模型列表。 |
| `language` | `null` | 可选的 ISO-639 语言提示，例如 `"en"`、`"zh"`、`"ko"` 或 `"ja"`。 |
| `maxDurationSec` | `120` | WebUI 单次录音的最长秒数。 |
| `maxUploadMb` | `25` | WebUI 音频上传大小上限。 |

为了向后兼容，Provider 和语言按以下顺序解析：

1. `transcription.provider` / `transcription.language`；
2. 旧字段 `channels.transcriptionProvider` / `channels.transcriptionLanguage`；
3. 内置默认值（`provider: "groq"`，不指定语言）。

顶层转写成为聊天渠道和 WebUI 麦克风输入的共享能力之前，使用的是旧 `channels.*` 转写字段。为了让旧 `config.json` 继续工作，nanobot 仍会读取它们，但新配置不应再优先使用。如果新旧字段同时存在，以顶层 `transcription` 为准。

转写凭据不会放在 `transcription` 中。请把 API Key 和可选 Endpoint 写进匹配的 Provider 配置：

```json
{
  "providers": {
    "groq": {
      "apiKey": "gsk-...",
      "apiBase": "https://api.groq.com/openai/v1"
    }
  },
  "transcription": {
    "provider": "groq",
    "language": "zh"
  }
}
```

只选择转写 Provider 并不会自动配置凭据。例如，为兼容旧配置，有效 Provider 可能默认成 Groq；但只有 `providers.groq.apiKey` 或对应环境变量配置可用时，转写才真正可用。设置界面只会写入顶层 `transcription` 字段。

如果要添加新的转写 Provider，请查看 [`development.md`](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/docs/development.md#adding-a-transcription-provider)。

## 渠道设置

在侧栏打开**应用 → 聊天平台**，选择平台并按凭据或二维码流程设置；渠道专用选项位于**高级**。以下全局输出设置尚无图形控件，需要直接写入配置。

下面是适用于所有渠道的全局设置，写在 `~/.nanobot/config.json` 的 `channels` 下：

```json
{
  "channels": {
    "sendProgress": true,
    "sendToolHints": true,
    "sendMaxRetries": 3,
    "telegram": {
      "enabled": false
    }
  }
}
```

| 设置 | 默认值 | 作用 |
| --- | --- | --- |
| `sendProgress` | `true` | 将 Agent 文本进度流式发送到渠道。 |
| `sendToolHints` | `true` | 流式发送工具调用提示，例如 `read_file("…")`。 |
| `showCompactionNotices` | `false` | 内置聊天渠道是否发送自动上下文压缩通知。各渠道可覆盖；不会隐藏手动 `/compact` 反馈或 WebUI/TUI 结构化事件。 |
| `showReasoning` | `true` | 模型和渠道支持时显示推理内容。CLI、WebUI 和 Linear 智能体渠道可以显示这些内容。开启此项不会为不支持的渠道增加推理展示，也不会让模型公开隐藏的推理。它与 `sendProgress` 相互独立。 |
| `sendMaxRetries` | `3` | 每条出站消息的最大投递次数，包括第一次发送。配置范围为 0 至 10，但实际至少尝试 1 次。 |

非图像附件只会以本地路径引用加入用户消息，不会把内容直接注入模型 Prompt。启用文件工具时，Agent 可按需用 `read_file` 检查支持的文本、PDF、DOCX、XLSX 和 PPTX，或将原路径传给需要准确字节的其它工具。已弃用的 `channels.extractDocumentText` 仍可加载但会被忽略；附件路径继续遵守工具的工作区和媒体访问规则。

`channels.transcriptionProvider` 和 `channels.transcriptionLanguage` 是已经弃用的兼容字段。旧配置仍可把它们作为只读 Fallback；新配置应使用顶层 `transcription.provider` 和 `transcription.language`。

`sendProgress` 和 `sendToolHints` 也可以在单个渠道中覆盖。没有单独设置的渠道继续使用全局默认值：

```json
{
  "channels": {
    "sendProgress": true,
    "sendToolHints": true,
    "telegram": {
      "enabled": true,
      "sendProgress": false,
      "sendToolHints": false
    },
    "websocket": {
      "enabled": true,
      "sendToolHints": true
    }
  }
}
```

内置聊天渠道的自动上下文压缩通知默认静默，包括企业微信、Telegram 和 Discord。压缩仍执行，WebUI/TUI 的结构化状态及历史仍保留。手动 `/compact` 仍反馈开始、完成、失败或取消。`sendProgress` 与此策略独立。

在 `config.json` 设置 `channels.showCompactionNotices: true` 可全局启用。渠道显式 `true` 或 `false` 覆盖全局值，省略或 `null` 继承。全局项需要直接配置；QQ 的 WebUI 高级设置支持**默认**以继承全局，保存其他选项不会改变继承关系。编辑配置后重启网关。

例如，全局显示但企业微信保持静默：

```json
{
  "channels": {
    "showCompactionNotices": true,
    "wecom": {
      "showCompactionNotices": false
    }
  }
}
```

已有 QQ 显式值会保留。QQ C2C/群消息 API 没有编辑或撤回接口，启用后每条通知都是独立永久消息。此设置只影响自动聊天通知，不改变压缩执行、保存的历史、结构化状态或手动命令反馈。第三方渠道插件需实现相同的渲染策略才能遵循此选项。

Telegram `richMessages` 默认为 `false`。仅在明确需要 Bot API 10.1 `sendRichMessage` 渲染时启用；会显示“不支持的消息”的 Telegram Web 客户端应保持关闭。

### 重试行为

渠道重试刻意保持简单。

渠道 `send()` 抛出异常时，nanobot 会在 Channel Manager 层重试。`channels.sendMaxRetries` 默认为 `3`，而且包含第一次发送。

- **第 1 次**：立即发送；
- **第 2 次**：等待 `1s` 后重试；
- **第 3 次**：等待 `2s` 后重试；
- **更高重试次数**：Backoff 依次为 `1s`、`2s`、`4s`，之后保持在 `4s` 上限；
- **暂时失败**：网络抖动和临时 API 限制通常能在下一次尝试中恢复；
- **永久失败**：Token 无效、访问被撤销或渠道被封禁会耗尽重试次数，然后明确失败。

> [!NOTE]
> 这是有意设计的约定：渠道实现应在投递失败时抛出异常，由 Channel Manager 统一负责重试策略。
>
> 有些渠道仍可能先执行少量 API 专用重试。例如，Telegram 会单独重试 Timeout 和 Flood Control 错误，最终失败才会交给 Manager。
>
> 如果渠道完全不可达，nanobot 无法通过同一个渠道通知用户。请在日志中查找 `Failed to send to {channel} after N attempts`，发现持续投递失败。

## 文件搜索

安装 ripgrep（`rg`）后，nanobot 会自动使用它替代内置的 `grep` 和 `find_files` 工具。

## 网页工具

打开**设置 → 能力 → 网页访问**，启用或关闭工具，并设置搜索与网页阅读。在**配置 → 高级选项**中设置**使用代理**和 User-Agent，共享代理地址及 SSRF 例外位于**设置 → 高级**。按提示重启。

搜索和网页阅读默认启用。下面示例对应 `tools.web` 配置；关闭**网页访问**会同时从模型工具列表移除 `web_search` 和 `web_fetch`。

要同时从发送给 LLM 的工具列表中移除 `web_search` 和 `web_fetch`，请把 `tools.web.enable` 设为 `false`：

```json
{
  "tools": {
    "web": {
      "enable": false
    }
  }
}
```

内置网页抓取和 HTTP/SSE MCP 连接共用同一套 SSRF Guard。默认情况下，它会阻止 Loopback、RFC1918/私有地址段、CGNAT/Tailscale 地址段、Link-local 地址和云平台 Metadata Endpoint。确实需要访问可信私有地址段时，请通过 `tools.ssrfWhitelist` 明确豁免：

```json
{
  "tools": {
    "ssrfWhitelist": ["100.64.0.0/10"]
  }
}
```

白名单应尽可能窄，例如单个主机 CIDR（`192.168.1.50/32`）。它对共享 SSRF 防护全局生效，不只限于一个工具或 MCP 服务。这套防护不拦截 Shell 命令或 stdio MCP 进程的网络流量；命令沙箱也允许联网。需要阻止出站连接时，应配置主机或容器出口控制。

网页访问和 HTTP/SSE MCP 可使用[共享网络代理](#shared-network-proxy)。关闭**使用代理**时，保留通常的环境代理及 `NO_PROXY` 行为。

先在**设置 → 高级 → 共享代理**保存地址，再打开**设置 → 能力 → 网页访问 → 配置 → 高级选项 → 使用代理**。此开关覆盖搜索和网页阅读，Provider 与 MCP 有各自开关；浏览器使用自己的网络设置。可在启用网页访问前配置代理，按提示重启。

> [!TIP]
> 统一设置 `network.proxy`，再启用 `tools.web.useProxy`：
>
> ```json
> { "network": { "proxy": "http://127.0.0.1:7890" }, "tools": { "web": { "useProxy": true } } }
> ```
>
> 使用代理时仍检查 URL 安全性，但最终 DNS 解析和出站访问由代理控制，只使用可信代理。打开**使用代理**后，共享地址优先于环境代理，包括 `NO_PROXY`。

### `tools.web`

| 配置项 | 类型 | 默认值 | 作用 |
| --- | --- | --- | --- |
| `enable` | boolean | `true` | 启用或关闭全部内置网页工具（`web_search` + `web_fetch`）。 |
| `useProxy` | boolean | `false` | 让搜索与网页阅读使用[共享网络代理](#shared-network-proxy)。 |
| `userAgent` | string 或 null | `null` | 所有网页请求使用的 User-Agent Header。为 null 时使用浏览器 User-Agent。 |

### 网页搜索

在**设置 → 能力 → 网页访问**选择搜索 Provider，按要求填写 Key 或地址，设置结果数。保存后提一个需要当前信息的问题。手动配置位于 `tools.web.search`。

默认使用 `duckduckgo`，无需 API Key，安装后即可工作。

| Provider | 配置字段 | 环境变量 Fallback | 是否免费 |
| --- | --- | --- | --- |
| `brave` | `apiKey` | `BRAVE_API_KEY` | 否 |
| `tavily` | `apiKey` | `TAVILY_API_KEY` | 否 |
| `serper` | `apiKey` | `SERPER_API_KEY` | 查看服务商当前套餐 |
| `anysearch` | `apiKey`（可选） | `ANYSEARCH_API_KEY` | 无 Key 可用匿名额度，频率限制较低 |
| `deepseek` | `apiKey` | —（需显式设置字段，可使用环境变量插值） | 查看服务商当前套餐 |
| `jina` | `apiKey` | `JINA_API_KEY` | 免费额度（1000 万 Token） |
| `kagi` | `apiKey` | `KAGI_API_KEY` | 否 |
| `olostep` | `apiKey` | `OLOSTEP_API_KEY` | 否 |
| `bocha` | `apiKey` | `BOCHA_API_KEY` | 免费额度（Startup 100 万次调用） |
| `volcengine` | `apiKey` | `VOLCENGINE_SEARCH_API_KEY` 或 `WEB_SEARCH_API_KEY` | 每月额度，超出后付费 |
| `keenable` | `apiKey`（可选） | `KEENABLE_API_KEY` | 是（无需 Key；Key 可提高限制） |
| `searxng` | `baseUrl` | `SEARXNG_BASE_URL` | 是（自托管） |
| `duckduckgo`（默认） | — | — | 是 |

**Brave：**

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

**Tavily：**

```json
{
  "tools": {
    "web": {
      "search": {
        "provider": "tavily",
        "apiKey": "${TAVILY_API_KEY}"
      }
    }
  }
}
```

**Jina**（免费额度 1000 万 Token）：

```json
{
  "tools": {
    "web": {
      "search": {
        "provider": "jina",
        "apiKey": "${JINA_API_KEY}"
      }
    }
  }
}
```

**Kagi：**

```json
{
  "tools": {
    "web": {
      "search": {
        "provider": "kagi",
        "apiKey": "${KAGI_API_KEY}"
      }
    }
  }
}
```

**Olostep：**

```json
{
  "tools": {
    "web": {
      "search": {
        "provider": "olostep",
        "apiKey": "${OLOSTEP_API_KEY}"
      }
    }
  }
}
```

也可以在环境中设置 `OLOSTEP_API_KEY`，不把它保存在配置中。

**Bocha**（针对 AI 优化，提供免费额度）：

```json
{
  "tools": {
    "web": {
      "search": {
        "provider": "bocha",
        "apiKey": "${BOCHA_API_KEY}"
      }
    }
  }
}
```

请在 [open.bochaai.com](https://open.bochaai.com) 创建 API Key。Bocha 返回为 AI 消费优化的结构化结果，并可附带摘要。也可以在环境中设置 `BOCHA_API_KEY`，不把它保存在配置中。

**火山引擎搜索：**

```json
{
  "tools": {
    "web": {
      "search": {
        "provider": "volcengine",
        "apiKey": "${VOLCENGINE_SEARCH_API_KEY}"
      }
    }
  }
}
```

为了兼容火山引擎网页搜索 Skill，也可以设置 `WEB_SEARCH_API_KEY`。先在[火山引擎联网搜索控制台](https://console.volcengine.com/search-infinity/web-search)创建 Key，再从 [API Key 页面](https://console.volcengine.com/search-infinity/api-key)复制。火山引擎 Ark Key 与它相互独立，不能用于这个搜索 Provider。

**Keenable**（免费额度无需 API Key）：

```json
{
  "tools": {
    "web": {
      "search": {
        "provider": "keenable"
      }
    }
  }
}
```

Keenable 通过无需 Token 的公共 Endpoint 提供开箱即用的搜索，免费额度限制为每小时 1,000 次请求。要移除每小时限制，请从 [keenable.ai](https://keenable.ai) 获取 `apiKey`，或设置 `KEENABLE_API_KEY`。

**Serper**（Google Search API）：

```json
{
  "tools": {
    "web": {
      "search": {
        "provider": "serper",
        "apiKey": "${SERPER_API_KEY}"
      }
    }
  }
}
```

请在 [serper.dev](https://serper.dev) 创建 Key。也可以在环境中设置 `SERPER_API_KEY`，不把它保存在配置中。

**SearXNG**（自托管，无需 API Key）：

```json
{
  "tools": {
    "web": {
      "search": {
        "provider": "searxng",
        "baseUrl": "https://searx.example"
      }
    }
  }
}
```

**DuckDuckGo**（零配置）：

```json
{
  "tools": {
    "web": {
      "search": {
        "provider": "duckduckgo"
      }
    }
  }
}
```

**AnySearch**（Key 可选，提供匿名额度）：

手动配置

```json
{
  "tools": {
    "web": {
      "search": {
        "provider": "anysearch"
      }
    }
  }
}
```

不填 Key 时使用限额较低的匿名额度。可以从 [anysearch.com](https://anysearch.com/console/api-keys) 获取 Key，填写 `apiKey` 或环境变量 `ANYSEARCH_API_KEY`。该服务还提供垂直领域搜索与整页内容提取。

**DeepSeek**（需要 Key，使用独立的 Search API）：

手动配置

```json
{
  "tools": {
    "web": {
      "search": {
        "provider": "deepseek",
        "apiKey": "${DEEPSEEK_SEARCH_KEY}"
      }
    }
  }
}
```

从 [platform.deepseek.com](https://platform.deepseek.com) 创建 Key，在 `tools.web.search.apiKey` 直接填写或使用 `${VAR_NAME}` 引用。缺少凭据会报配置错误，不会切换到其他搜索服务。

去除首尾空白后，查询不能超过 128 个 Unicode 字符，超长会被拒绝。服务限额、查询语法和计费以 [DeepSeek Search API 文档](https://api-docs.deepseek.com/zh-cn/guides/search/)为准。

#### `tools.web.search`

| 配置项 | 类型 | 默认值 | 作用 |
| --- | --- | --- | --- |
| `provider` | string | `"duckduckgo"` | 搜索后端：`brave`、`tavily`、`jina`、`kagi`、`olostep`、`bocha`、`volcengine`、`keenable`、`serper`、`anysearch`、`deepseek`、`searxng`、`duckduckgo`。 |
| `apiKey` | string | `""` | 使用 API 的搜索 Provider 所需 Key。 |
| `baseUrl` | string | `""` | SearXNG 基础 URL。 |
| `maxResults` | integer | `5` | 每次搜索返回的结果数，范围为 1 至 10。 |

### 网页抓取

在**设置 → 能力 → 网页访问**展开阅读选项，选择是否使用 Jina Reader 并保存。**配置 → 高级选项 → 使用代理**采用**设置 → 高级 → 共享代理**中的地址。

> [!TIP]
> 如果遇到 JavaScript Proof-of-work 或 Cloudflare Captcha，可以设置一个随机 User Agent，并关闭 Jina Reader：
>
> ```json
> { "tools": { "web": { "userAgent": "Not-A-Browser", "fetch": { "useJinaReader": false } } } }
> ```

默认情况下，nanobot 使用第三方 API [Jina Reader](https://jina.ai/reader/) 把任意网页转换成便于 LLM 阅读的 Markdown。如果它失败，则回退到基于 [readability-lxml](https://github.com/buriy/python-readability) 的本地转换。

> [!NOTE]
> 使用远程 Reader 会把抓取 URL 本身披露给第三方服务。nanobot 会检测带 Userinfo、签名或 Token 风格 Query 的明显凭据 URL，并改为本地抓取，但无法可靠识别嵌在路径中的 Secret，例如 Bot Token 或 Webhook URL。如果抓取 URL 绝不能离开本机，请设置 `useJinaReader: false`。

如果希望始终使用本地转换，请这样强制关闭：

```json
{
  "tools": {
    "web": {
      "fetch": {
        "useJinaReader": false
      }
    }
  }
}
```

#### `tools.web.fetch`

| 配置项 | 类型 | 默认值 | 作用 |
| --- | --- | --- | --- |
| `useJinaReader` | boolean | `true` | 为 true 时，优先使用 Jina Reader，而不是本地转换。 |

## 图像生成

图像生成在 `tools.imageGeneration` 下设置，并使用所选 Provider 的 `providers.<name>` 配置块中的凭据。

WebUI 用法、Provider 示例、生成文件存储和故障排查，请查看[生成与编辑图像](image-generation.md)。

## MCP（Model Context Protocol）

打开**应用 → 工具 → MCP**，选择预设或**添加 MCP 服务**，填写 stdio 命令或 HTTP/SSE 地址。在编辑器配置身份验证和启用工具，保存后按连接或重启提示操作。

> [!TIP]
> 配置格式兼容 Claude Desktop 和 Cursor，可以直接复制任意 MCP Server README 中的配置。

nanobot 支持 [MCP](https://modelcontextprotocol.io/)，可以连接外部工具 Server，并把它们当作原生 Agent 工具使用。

把 MCP Server 加入 `config.json`：

```json
{
  "tools": {
    "mcpServers": {
      "filesystem": {
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/dir"]
      },
      "my-remote-mcp": {
        "url": "https://example.com/mcp/",
        "headers": {
          "Authorization": "Bearer xxxxx"
        }
      }
    }
  }
}
```

支持两种 Transport：

| 模式 | 配置 | 示例 |
| --- | --- | --- |
| **Stdio** | `command` + `args` | 通过 `npx` / `uvx` 启动本地进程 |
| **Streamable HTTP / SSE** | `url` + 可选 `headers` | 远程 Endpoint（`https://mcp.example.com/mcp`） |

远程 HTTP 服务器可以使用浏览器 OAuth，而不必使用静态 Header。在 WebUI 中打开 **应用 → 工具 → MCP → Add MCP server**，选择 **Custom**，再选择 HTTP 或 SSE，并在 **Authentication** 下选择 **OAuth**。保存服务器后点击 **Connect**。手动配置时，请添加 `auth: "oauth"`，然后在 **应用 → 工具 → MCP** 中完成连接。Xmind、Notion 和 Linear 等已知 Preset 会在首次点击时自动添加配置。

[MCP 服务预设](mcp-presets.md)包含使用浏览器登录或 API Key 的托管服务，也包括 Google Workspace、Microsoft 365、Firebase 和数据库等本地服务。Metabase、Sigma 等先要求填写实例或组织的 MCP URL。凭据字段填写 Token 本身，nanobot 会添加所需的身份验证请求头。

```json
{
  "tools": {
    "mcpServers": {
      "notion": {
        "type": "streamableHttp",
        "url": "https://mcp.notion.com/mcp",
        "auth": "oauth"
      }
    }
  }
}
```

nanobot 会打开服务器的授权页面，并通过网关处理回调。热重载成功时，工具会立即可用；否则 WebUI 会要求重启。OAuth Token 和动态客户端注册数据保存在 nanobot 数据目录下的 `auth/mcp.json`，不会写入 `config.json`。从 Apps 删除 MCP 服务器也会删除已保存的 OAuth 凭据。缺少凭据时，正常启动网关不会打开浏览器或注册新 OAuth 客户端；只有用户点击 **Connect** 后才会开始交互式授权。

远程访问 WebUI 时建议使用 HTTPS。设置 `channels.websocket.publicWsUrl` 为浏览器可访问的 `wss://` Endpoint，使 nanobot 能注册匹配的 HTTPS 回调并自动完成流程。Loopback WebUI 可以使用 HTTP。远程 WebUI 若通过普通 HTTP 提供，nanobot 会改为注册 localhost 回调，并要求你在授权后粘贴浏览器地址栏中的完整回调 URL。

> [!IMPORTANT]
> HTTP/SSE MCP URL 会在探测或连接前进行验证，每次出站 MCP HTTP 请求也会在跟随 Redirect 前再次验证。`localhost`、`127.0.0.1`、RFC1918/私有 IP、CGNAT/Tailscale 地址段、Link-local 地址和云平台 Metadata Endpoint 默认被阻止。因此，以前能工作的本地或私有 HTTP MCP 配置可能会失效，直到通过 `tools.ssrfWhitelist` 明确允许。尽量使用单 Host CIDR，例如 `127.0.0.1/32`、`::1/128` 或 `192.168.1.50/32`。Stdio MCP Server 不受影响。

响应较慢的 Server 可以通过 `toolTimeout` 覆盖默认每次调用 30 秒的超时：

```json
{
  "tools": {
    "mcpServers": {
      "my-slow-server": {
        "url": "https://example.com/mcp/",
        "toolTimeout": 120
      }
    }
  }
}
```

通过 `enabledTools`，可以只注册 MCP Server 中的一部分工具：

```json
{
  "tools": {
    "mcpServers": {
      "filesystem": {
        "command": "npx",
        "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/dir"],
        "enabledTools": ["read_file", "mcp_filesystem_write_file"]
      }
    }
  }
}
```

`enabledTools` 既接受原始 MCP 工具名称，例如 `read_file`，也接受 nanobot 包装后的工具名称，例如 `mcp_filesystem_write_file`。

- 省略 `enabledTools`，或将其设为 `["*"]`：注册全部能力，包括工具、Resource 和 Prompt；
- 将 `enabledTools` 设为 `[]`：不注册该 Server 的任何工具。Resource 和 Prompt 也会跳过，因为它们没有逐名称 Filter；
- 将 `enabledTools` 设为非空名称列表：只注册这些工具，不注册 Resource 和 Prompt。

MCP 工具会在启动时自动发现并注册。LLM 可以把它们与内置工具一起使用，无需额外配置。

## 安全

在**设置 → 高级**配置工作区限制、命令执行沙箱、SSRF 例外和远程软件包安装，按提示重启。权限只授予任务所需的最小范围；聊天平台的访问控制在**应用 → 聊天平台**设置。

> [!TIP]
> 生产部署建议同时启用 `"restrictToWorkspace": true` 和命令沙箱（Linux 使用 `"bwrap"`，macOS 使用 `"seatbelt"`）。前者提供应用层工作区检查，后者提供 Shell 命令的进程级文件系统隔离。

API Key、Token 等 Secret 请参阅[用环境变量保存 Secret](#environment-variables-for-secrets)，避免直接写入 `config.json`。

> [!NOTE]
> 受限 WebUI 聊天选择 Agent 工作区以外的项目时，该项目会成为普通文件与 Shell 边界。Nanobot 只为内置 Skills、Agent 工作区的 `skills/` 目录，以及精确的 Agent `memory/history.jsonl` 文件增加能力限定的只读访问。相邻的记忆/档案文件和所有跨工作区写入仍会被拒绝。Agent 所有的 `SOUL.md` 与 `USER.md` 会直接组装进模型上下文，这不会扩大文件工具对 Agent 工作区的访问范围。

受限会话可以读取所选项目之外的 `memory/wiki/`。这项例外不授予写权限，不扩大对其他记忆文件的访问，也不扩大浏览器文件预览范围。

在**设置 → 高级 → 命令沙箱**中，用**检查沙箱**在临时目录验证已保存的启动器和基本工作区访问。这不执行你的命令，也不能证明所有隔离属性。聊天中的启动器缺失或被拒提示可直达设置，不会关闭隔离或重试命令。保存设置后重启网关生效。

| 配置项 | 默认值 | 作用 |
| --- | --- | --- |
| `tools.restrictToWorkspace` | `false` | 为 `true` 时，对识别工作区的工具启用 nanobot 应用层 Guard。文件工具会把路径解析到活动工作区下；选定内部 Root 可以添加为只读，或明确允许写入；媒体上传默认只读。Shell 执行会拒绝工作区外的 `working_dir`，并尽力检查命令路径，但这不是操作系统 Sandbox。 |
| `tools.maxSessionMessagesPerMinute` | `6` | 任一来源 Session 在滚动 60 秒内可发送的最多消息数；超出后会拒绝发送，防止 Agent 失控循环。 |
| `tools.exec.sandbox` | `""` | 命令沙箱：Linux 用 `"bwrap"`，macOS 用 `"seatbelt"`。允许读写工作区、只读媒体、必要系统路径和指定额外绑定，除允许根目录外拒绝访问工作区父目录；凭据应放在工作区和绑定之外。自动启用文件工具的工作区限制。bwrap 需要 bubblewrap（`apt install bubblewrap`，Docker 已预装）；seatbelt 使用 macOS `sandbox-exec(1)`，将 `HOME`、`TMPDIR` 设为工作区，临时文件可用 `mktemp "$TMPDIR/job.XXXXXX"`。两者都不限制联网。Windows 会警告并在没有操作系统沙箱的情况下执行。 |
| `tools.exec.sandboxLauncher` | `""` | 网关上可信沙箱启动器的可选绝对路径。留空时使用系统查找。启动器及其父目录应由 root 所有，不可被普通用户写入，且不在工作区或其可写挂载中。不要指向智能体可写的位置。 |
| `tools.exec.enable` | `true` | 为 `false` 时，完全不注册 Shell `exec` 工具。需要彻底关闭 Shell 命令执行时使用。 |
| `tools.exec.maxRuntime` | `3600` | 从进程启动起计算的默认硬时限秒数，有输出也不延长。仅在可信配置中使用 `0` 表示不限制。 |
| `tools.exec.maxRuntimeLimit` | `86400` | 模型显式请求运行时长的正整数上限，不限制或改变可信配置的默认值。 |
| `tools.exec.idleTimeout` | `300` | 没有 stdout 或 stderr 的最长秒数，之后执行空闲策略；`0` 关闭空闲检查。 |
| `tools.exec.idleAction` | `"report"` | `"report"` 仅报告空闲，`"terminate"` 停止命令。 |
| `tools.exec.timeout` | 别名 | `maxRuntime` 的旧名，不是空闲超时；显式值（包括 `0`）保留硬时限含义。不要同时设置两个名称。 |
| `tools.exec.pathPrepend` | `""` | 运行 Shell 命令时添加到 `PATH` 开头的目录。希望某个配置工具优先被找到时使用，例如 Python 虚拟环境的 `bin` 或 `Scripts` 目录。 |
| `tools.exec.pathAppend` | `""` | 运行 Shell 命令时追加到 `PATH` 末尾的目录，例如为 `ufw` 添加 `/usr/sbin`。 |
| `tools.exec.sandboxRoBinds` | `[]` | 命令沙箱额外只读路径，例如配合 `pathPrepend` 或 `pathAppend` 使用的工具目录。仅沙箱启用时，Shell 绝对路径检查才允许这些根目录。只绑定可安全读取的内容；等于或包含工作区的路径会被忽略，避免暴露被遮挡的父目录。 |
| `tools.exec.sandboxRwBinds` | `[]` | 沙箱额外可写的可信缓存或临时目录。谨慎授权，命令可在其中写入。等于或包含活动工作区的路径会被忽略。 |
| `tools.webuiAllowRemotePackageInstall` | `false` | 为 `false` 时，只有与 nanobot 同一台机器上打开的浏览器才能通过 WebUI 安装缺少的可选包。只有可信远程管理员确实可以向当前 nanobot 环境安装 Python 包时，才设为 `true`。 |
| `tools.ssrfWhitelist` | `[]` | 从共享 SSRF Guard 中豁免的 CIDR 地址段；网页抓取和 HTTP/SSE MCP 连接都会使用。优先使用 `192.168.1.50/32` 等精确 Host CIDR；宽泛地址段会扩大 SSRF 暴露面。 |
| `channels.*.allowFrom` | 省略 | 使用公共发送者白名单的渠道：省略要求配对，`["*"]` 允许所有人，也可列出用户 ID。Slack、Mattermost 使用 `dm.policy` / `dm.allowFrom` 且默认开放私聊，群聊策略需独立检查。详见[配对](#pairing)。 |

每次新用户请求会带上仅模型可见的当前项目和文件访问限制，使用与工具相同的策略解析，也包含命令沙箱施加的限制。它不授予权限，不改变操作系统权限。信息与该请求一起保存，不改写旧消息；切换项目或压缩后，新请求会刷新。聊天视图不显示它，每个请求只增加少量输入文本，工具续跑和临时重试复用原值。访问模式变更不改写系统提示、工具定义或历史消息；项目切换或压缩可能改变提示前缀，缓存命中仍取决于 Provider。

路径错误可由智能体调用 `my(action="check", key="workspace_sandbox")` 排查，返回当前工具目录及有效工作区限制。旧 `workspace` 只是智能体目录显示值，不选择项目也不授予权限。`exec_config` 可查看命令沙箱及额外绑定；绑定不会扩大文件工具权限，也不允许工作区之外的 Shell `working_dir`。操作系统权限仍适用。`workspace_sandbox.enforced` 表示外部沙箱标记，不表示配置的命令沙箱已成功启动。

**Docker 安全**：官方镜像最终以非 Root 用户（`nanobot`，UID 1000）运行，并预装 bubblewrap。默认 `docker-compose.yml` 只保留 Root EntryPoint 初始化 Bind Mount 所有权并切换到 UID 1000 所需的 `CHOWN`、`SETGID`、`SETUID` Capability，同时启用 `no-new-privileges`，使最终进程无法重新获得这些启动权限；Docker 默认 AppArmor/seccomp 仍保持启用。若在 Docker 内启用 `"tools.exec.sandbox": "bwrap"`，请额外加载 `docker-compose.bwrap.yml`，并确保 Host 允许无特权 User Namespace；Override 无法绕过 Host 限制。

### 命令执行的时限

命令执行分别检查硬时限和无输出时长。默认最多运行一小时；五分钟没有 stdout 或 stderr 会报告空闲，但不停止命令。输出只重置空闲计时，不延长硬时限，持续打印的命令也可能因硬时限停止。

在 `config.json` 的 `tools.exec` 设置后重启网关：

```json
{
  "tools": {
    "exec": {
      "maxRuntime": 3600,
      "maxRuntimeLimit": 86400,
      "idleTimeout": 300,
      "idleAction": "report"
    }
  }
}
```

时长均为整数秒，也接受 `max_runtime`、`max_runtime_limit`、`idle_timeout`、`idle_action`，保存时使用 camelCase。设置页的命令运行时长控件修改硬时限默认值，可选择预设、输入不超过 `maxRuntimeLimit` 的整数秒，或选择**无时间限制**。更长的可信默认值可直接写入配置，编辑其他设置不会覆盖它。智能体可用 `my(action="check", key="exec_config")` 查看已加载值。

模型可显式请求不超过 `maxRuntimeLimit` 的硬时长。这个正整数上限只约束工具调用参数，不约束可信默认值；`maxRuntime` 可比它大，也可为 `0`。修改默认值不会联动修改默认 86400 秒的 `maxRuntimeLimit`。模型省略参数时使用可信默认值，但不能显式请求无限时长。可信命令需要取消两种时限时，还要把 `idleTimeout` 设为 `0`。

旧 `timeout` 仍表示硬时限：`"timeout": 60` 在 60 秒后终止，`"timeout": 0` 无硬截止时间。`timeout` 与 `maxRuntime` 只能选择一个。

`exec` 默认先等待最多 1 秒，命令仍运行时返回活动会话 ID。用 `exec_session` 和该 ID 读取输出、等待或停止，不要因尚未结束就重复启动。`yield_time_ms`（0–30000 毫秒）只改变首次等待，不改变命令运行预算。省略时标准输入关闭；需要交互输入时显式设置。`exec_session` 等待也受 `timeout_ms` 限制，包括 `until_exit: true`；等待超时不会停止命令。直接的 `!` 命令仍等待完整结果。

结果会区分硬时限终止和空闲。`idleAction: "report"` 让静默命令继续在硬时限内运行；`"terminate"` 则停止并报告原因。两种检查无需轮询。命令结束、达到终止时限或所属会话取消、删除时会清理。工具的等待超时既不终止命令，也不重置运行或空闲时钟。

没有输出不代表卡住：构建、下载和缓冲程序可能正在工作。只有接收到的 stdout、stderr 字节算活动，重定向到文件的输出不计入，读取日志也不会刷新空闲时钟。检查不会识别提示或自动作答。只有允许终止静默命令时才使用 `"terminate"`；需要限制总运行时间时设置有限硬时限。Shell 会话不是持久化任务，不应替代调度器或服务管理器。命令启动后台服务后退出，后者不再受这些计时控制。

启用 Unix 沙箱后，所选 Shell 和登录配置在沙箱内运行，使用工作区范围的 `HOME`。暴露的系统路径之外的自定义解释器需要显式只读绑定。命令 PATH 设置不能选择或替换主机沙箱启动器。将 `bwrap` 安装到操作系统默认可执行文件搜索路径，通常为 `/bin:/usr/bin`；Seatbelt 使用 `/usr/bin/sandbox-exec`。启动器缺失或失败时，绝不会回退到无沙箱执行。

## 配对

通过简单的配对码交换，用户无需编辑配置就能获得 Bot 访问权。新用户可以使用；已有用户从新渠道连接时也可以使用，例如已经在 Telegram 获批，现在又开始设置 Discord。

### 工作流程

1. 用户在支持配对、但自己尚未获批的渠道中向 Bot 发送私聊。这包括 Telegram、Discord、微信，以及把 DM Policy 设为 `allowlist` 的 Slack、Mattermost 等渠道。
2. Bot 返回类似 `ABCD-EFGH` 的配对码，并让用户转发给你。
3. 你批准这个配对码：

```text
/pairing approve ABCD-EFGH
```

4. 用户现在可以正常与 Bot 聊天。

配对码仅在**私聊**发放。Telegram、Discord 等公共发送者白名单渠道，也会拒绝未获批且不在静态白名单中的群聊发送者。Slack、Mattermost 的群聊策略独立于私聊配对：`groupPolicy: "mention"` 允许频道成员通过提及调用机器人。仅开放私聊时，使用 `groupPolicy: "allowlist"` 并保持 `groupAllowFrom` 为空。若要允许指定群聊，则在列表中填写这些频道的 ID。批准一个私聊用户，不会把群聊也限制为只有该用户可用。

### 仅配对模式

Telegram、Discord 等公共发送者白名单渠道，省略 `allowFrom` 会要求批准，未获批用户可私聊申请配对码。Slack、Mattermost 是例外，默认开放私聊。以下 Telegram 示例通过配对管理访问：

```json
{
  "channels": {
    "telegram": {
      "enabled": true
    }
  }
}
```

Slack 和 Mattermost 私聊默认开放。要在那里使用配对，请把渠道的 `dm.policy` 设为 `"allowlist"`，并让 `dm.allowFrom` 保持为空，直到用户获批：

```json
{
  "channels": {
    "slack": {
      "enabled": true,
      "dm": { "policy": "allowlist" }
    }
  }
}
```

如果确实希望无需批准、允许所有人：

```json
{
  "channels": {
    "telegram": {
      "enabled": true,
      "allowFrom": ["*"]
    }
  }
}
```

### 管理访问权

| 命令 | 作用 |
| --- | --- |
| `/pairing` | 显示所有待处理的配对请求 |
| `/pairing approve <code>` | 批准请求，发送者随后可以聊天 |
| `/pairing deny <code>` | 拒绝待处理请求 |
| `/pairing revoke <user_id>` | 从当前渠道移除之前获批的用户 |
| `/pairing revoke <channel> <user_id>` | 从指定渠道移除用户 |

可以在 `/pairing list` 的输出中查找 User ID。

也可以从终端执行：

```bash
nanobot agent -m "/pairing list"
nanobot agent -m "/pairing approve ABCD-EFGH"
```

## Gateway 心跳

WebUI 没有心跳注册和检查间隔控件；直接编辑 `config.json` 并重启网关。

运行 `nanobot gateway` 时，默认注册受保护的心跳定时任务，周期性检查活动工作区的 `HEARTBEAT.md`。

```json
{
  "gateway": {
    "heartbeat": {
      "enabled": true,
      "intervalS": 1800
    }
  }
}
```

如果 `HEARTBEAT.md` 的 `## Active Tasks` 下有任务，智能体会执行，并只将有用、可操作的结果发送到最近活动的聊天目标。没有任务或没有值得报告的变化时，保持静默。

需要反复后台检查、但不想每次收到通知时，使用 `HEARTBEAT.md`。需要在来源会话中运行并通常回传结果的计划任务，使用 `cron` 工具。

心跳在定时任务列表中显示为 `heartbeat`，不能通过 `cron` 工具删除。关闭时设置 `gateway.heartbeat.enabled: false` 并重启网关。

| 配置项 | 默认值 | 作用 |
| --- | --- | --- |
| `gateway.heartbeat.enabled` | `true` | 网关启动时注册内置心跳任务 |
| `gateway.heartbeat.intervalS` | `1800` | 检查间隔秒数 |
| `gateway.restartMode` | `auto` | `/restart` 策略：Windows 前台默认 `spawn`，其他环境默认 `exec`。WinSW、nssm 等服务管理器场景使用 `exit`，由管理器重启 |

### 自定义心跳通知评估

需要调整哪些结果值得通知时，将提示词放在 `<workspace>/prompts/evaluator.md`。以随包提供的 `evaluator.md` 为基础，并保留调用 `evaluate_notification` 的要求；没有该调用就不会发出通知。

## 子智能体并发

在**设置 → 高级 → 运行限制**修改**并发子智能体**，按提示重启。

默认同时运行四个子智能体；超出部分等待空闲容量，不会直接拒绝。本地模型服务无法容纳多份 KV Cache 时可降低上限，Provider 支持更多并行任务时可提高。

手动配置

```json
{
  "agents": {
    "defaults": {
      "maxConcurrentSubagents": 2
    }
  }
}
```

旧配置中的 `agents.defaults.failOnToolError` 已弃用，会被静默忽略。

| 配置项 | 默认值 | 作用 |
| --- | --- | --- |
| `agents.defaults.maxConcurrentSubagents` | `4` | 同时运行的子智能体上限，额外任务等待容量 |

## 自动压缩

在**设置 → 系统 → 会话**调整**自动压缩空闲会话**和**空闲超时**，重启网关后生效。扫描间隔需要直接写入配置；立即压缩可使用 `/compact`。

会话空闲超过阈值后，nanobot 会总结对话上下文，减少后续请求的输入 Token。摘要是有损的，可能遗漏细节。返回会话后，模型接收摘要和新消息，而不是逐字重放摘要覆盖的消息。**原始对话仍保存在聊天历史里**，但空闲压缩后，即使其中最近的消息也不会再逐字加入模型上下文。

Provider 的缓存保留更久时，可延长空闲阈值。如果更重视完整上下文，可设为 `0` 关闭空闲压缩。

```json
{
  "agents": {
    "defaults": {
      "idleCompactAfterMinutes": 15,
      "idleCompactCheckIntervalSeconds": 60
    }
  }
}
```

| 配置项 | 默认值 | 作用 |
| --- | --- | --- |
| `agents.defaults.idleCompactAfterMinutes` | `15` | 自动压缩前的空闲分钟数，`0` 表示关闭 |
| `agents.defaults.idleCompactCheckIntervalSeconds` | `60` | 空闲会话扫描的最短间隔秒数；`0` 表示每次空闲 tick（约 1 秒）扫描 |

兼容旧别名 `sessionTtlMinutes`，新配置使用 `idleCompactAfterMinutes`。

重启 nanobot 后，压缩后的上下文仍可恢复。在聊天中使用 `/compact` 可立即压缩当前会话，不必等待空闲阈值。

## 时区

打开**设置 → 系统 → 时区**。启用**系统时区**跟随主机，关闭后可选择固定 IANA 时区；按提示重启。

新配置使用 `agents.defaults.timezoneMode: "auto"`，加载配置时检测主机的 IANA 时区，失败则回退为 `UTC`。需要固定时区时，将模式设为 `"manual"`，并指定有效的 [IANA 时区名称](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones)：

手动配置

```json
{
  "agents": {
    "defaults": {
      "timezoneMode": "manual",
      "timezone": "Asia/Shanghai"
    }
  }
}
```

自动模式下，检测到的时区优先于已保存的 `timezone`。旧配置只有显式 `timezone`、没有 `timezoneMode` 时，会按手动模式处理，保留原来的时区。

有效时区影响模型收到的运行时间信息，也作为未指定 `tz` 的 cron 表达式及未带时区偏移的一次性 `at` 时间的默认时区。

常见值：`UTC`、`America/New_York`、`America/Los_Angeles`、`Europe/London`、`Europe/Berlin`、`Asia/Tokyo`、`Asia/Shanghai`、`Asia/Singapore`、`Australia/Sydney`。

其他时区见 [IANA 时区数据库](https://en.wikipedia.org/wiki/List_of_tz_database_time_zones)。

## 共享会话

全局共享会话已移除。原有共享数据不会被删除，也不会复制到每个聊天中。新会话按渠道和聊天独立保存。 [从 0.4.1 升级](../advanced/updating.md#before-upgrading-from-041)

## 关闭指定 Skill

在侧栏打开 **应用 → 技能**，找到已安装的技能并切换开关。它控制智能体能否加载技能，不删除文件。

nanobot 提供内置技能，工作区可在 `skills/` 定义自有技能。手动配置时，将需要隐藏的技能目录名加入 `agents.defaults.disabledSkills`：

手动配置

```json
{
  "agents": {
    "defaults": {
      "disabledSkills": ["github", "weather"]
    }
  }
}
```

禁用的技能不会出现在主智能体或子智能体的技能摘要，也不参与始终加载的技能注入。

| 配置项 | 默认值 | 作用 |
| --- | --- | --- |
| `agents.defaults.disabledSkills` | `[]` | 不加载的技能目录名称，同时适用于内置和工作区技能 |

### Agent Plugins v1

将 [Agent Plugin](https://agent-plugins.org/) 安装到 `<workspace>/plugins/` 后，在**应用**中检查并启用。复制目录只代表安装，不会自动激活。插件可添加技能和 MCP 服务，原有的 Provider、渠道、工具、技能和 MCP 配置仍然可用。

技能逐步加载，也可以通过 `$skill-name` 调用；优先级为工作区 > 插件 > 内置。启用的 `stdio` 服务获得受约束的 `PLUGIN_ROOT` 和隔离的 `PLUGIN_DATA`；显式 `tools.mcpServers` 配置优先处理名称冲突。无效或越界组件会被忽略。运行状态应写入 `PLUGIN_DATA`，不能写进软件包目录。

修改任何打包文件都会停用插件，需要重新检查并启用。**插件使用 nanobot 相同的操作系统权限，声明的权限不是操作系统沙箱。** 只安装和启用可信插件。

## 工具提示最大长度

在**设置 → 高级 → 运行限制**修改**摘要长度**，按提示重启。

工具提示是调用工具时显示的短进度，例如 `$ cd …/project && npm test`。默认截断为 40 个字符，可通过 `agents.defaults.toolHintMaxLength` 调整：

手动配置

```json
{
  "agents": {
    "defaults": {
      "toolHintMaxLength": 120
    }
  }
}
```

| 配置项 | 默认值 | 作用 |
| --- | --- | --- |
| `agents.defaults.toolHintMaxLength` | `40` | 最多显示的字符数，范围 20–500；较大值能展示更多命令或路径 |
