# 故障排查

从与你看到的现象相符的检查开始，再按结果继续。先确认 nanobot 能启动、能收到模型回复，再排查浏览器或聊天应用。

## 快速诊断顺序

- \*\*找不到 `nanobot` 命令，或程序无法启动：\*\*查看[安装问题](#installation-problems)，用 `nanobot --version` 确认命令可用。
- \*\*程序能启动，但不回复：\*\*运行 `nanobot status`，确认配置、工作区和当前模型设置正确。这个命令不会连接模型；设置未完成时，按提示打开 WebUI 的 **Settings → Models** 或运行命令行向导。
- \*\*状态正常，但测试提问失败：\*\*运行 `nanobot agent -m "Hello!"`。失败时先处理[供应商与模型问题](#provider-and-model-problems)，再测试网关和聊天渠道。
- \*\*测试提问成功，但浏览器或聊天应用不可用：\*\*启动 `nanobot gateway`，根据现象查看[网关问题](#gateway-problems)、[WebUI 问题](#webui-problems)或[聊天应用问题](#chat-app-problems)。

`nanobot status` 只检查本地配置和供应商就绪状态，不发送模型请求。`nanobot agent -m "Hello!"` 成功只证明本地智能体能得到回复，不能代替网关、浏览器或聊天渠道的验收。

## WebUI 重启后出现空话题

WebUI 设置中的重启按钮不会创建对话，也不会向已有对话添加消息。重新打开 WebUI 或连接网关时，只有发送消息或执行其他会话操作，才会保存话题。

旧版网关在没有当前聊天时点击重启，可能保存一个空话题。更新网关可以阻止继续生成这类话题，但不会删除已经存在的内容；删除前请检查。手动输入的 `/restart` 命令仍会保留在该聊天的显示历史中。

如果其他标签页已重新连接，当前页的设置却仍不可用，请刷新该页。更新后的 WebUI 按标签页跟踪重启状态，不会因另一个标签页清除了共享标记而一直等待。

## 会话存储目录与工作区重叠

会话保存在智能体工作区之外的 `<config-dir>/sessions/<workspace-id>/`。启动提示路径冲突时，比较错误中列出的目录。可用的布局是 `bot/config.json`、`bot/sessions/` 和 `bot/workspace/`。

`--workspace` 会覆盖 `agents.defaults.workspace`，但不会搬迁会话。对于 `agent` 和 `gateway`，覆盖只作用于本次运行；`webui --workspace` 会将它保存到配置。

修复已有实例：

1. 停止实例，备份配置目录和工作区。
2. 保留工作区及其 `.nanobot/workspace-id`。把配置文件**连同运行数据，包括会话目录**移动到工作区之外。
3. 修改启动命令或服务中的 `--config`，检查相对路径，然后重启。

只搬配置文件会把历史留在原处。改用一个新工作区而没有一并迁移记忆、技能和 `.nanobot/workspace-id`，可能得到会话标识不同的空工作区。

## 如何阅读 nanobot status

`nanobot status` 不调用模型。它检查所选配置和工作区、解析环境变量引用，并验证当前供应商和模型所需的本地设置，不创建供应商客户端。

输出大致如下：

```text
nanobot Status

Config: /path/to/config.json ✓
Workspace: /path/to/workspace ✓
Model: provider/model-name (preset: primary)
Agent: ✓ provider/model configuration is ready
Provider A: not set
Provider B: ✓
Local Provider: ✓ http://localhost:11434/v1
OAuth Provider: ✓ (OAuth)
```

| 行 | 正常表现 | 不正常时怎么做 |
| --- | --- | --- |
| `Config` | 指向预期配置文件，并显示 `✓`。 | 运行 `nanobot onboard`；测试非默认实例时，为 `nanobot agent`、`gateway` 或 `serve` 指定 `--config`。 |
| `Workspace` | 指向预期工作区，并显示 `✓`。 | 运行 `nanobot onboard`、创建目录、修复权限，或在支持的命令中指定 `--workspace`。 |
| `Model` | 显示预期模型或预设名称。 | 将 `agents.defaults.modelPreset` 设为目标预设；如果在聊天中切换过模型，检查 `/model`。 |
| `Agent` | 显示 `provider/model configuration is ready`。 | 按输出中的 WebUI 或命令行设置路径完成配置，再次运行 `nanobot status`。 |
| 供应商行 | 当前预设使用的供应商显示 `✓`、OAuth 标记或本地地址。 | 先配置正在使用的供应商。未使用的供应商显示 `not set` 是正常的。 |

如果 `nanobot status` 正常，但 `nanobot agent -m "Hello!"` 失败，安装和配置路径通常没有问题。继续查看[供应商与模型问题](#provider-and-model-problems)。

## 安装问题

安装检查和模块启动必须使用同一个 Python。macOS/Linux 上可能是 `python3`，Windows 上可能是 `python` 或 `py`。

| 现象 | 检查方法 |
| --- | --- |
| `python: command not found` | macOS/Linux 尝试 `python3 --version`，Windows 尝试 `py --version`，再将文档中的 `python` 换成可用命令。 |
| `curl: command not found` | 一键安装程序无法下载脚本。安装 curl，或使用 `uv tool install nanobot-ai`、`pipx install nanobot-ai` 等隔离安装方式。 |
| 无法识别 `irm` | PowerShell 无法运行下载命令。改用 `uv tool install nanobot-ai`、`pipx install nanobot-ai`，或在自己管理的环境中执行 `py -m pip install nanobot-ai`。 |
| 无法下载 `raw.githubusercontent.com` | 网络、代理或防火墙阻止了脚本下载。从 PyPI 手动安装，或配置代理后重试。 |
| `nanobot: command not found` | 一键安装用户使用安装程序打印的完整命令。uv/pipx 用户使用已安装可执行文件的完整路径，或把工具管理器的可执行文件目录加入 `PATH`；不要用临时 `uv tool run` 或 `pipx run` 环境排查原安装。pip 用户在原安装环境中使用 `<installing-python> -m nanobot ...`。系统的 `python` 或 `py` 不一定包含隔离环境中的包。 |
| `No module named nanobot` | 当前 Python 与安装时不同。用安装时的命令执行 `python -m pip show nanobot-ai`、`python3 -m pip show nanobot-ai` 或 `py -m pip show nanobot-ai`。 |
| `pip is not available` | 安装程序使用虚拟环境时会尝试 `python -m ensurepip --upgrade`。失败后为该 Python 安装 pip，或使用自带 pip 的 Python 发行版。 |
| `externally-managed-environment` | 系统 Python 禁止全局 pip 安装。使用一键安装、`uv tool install nanobot-ai`、`pipx install nanobot-ai` 或虚拟环境，不要添加 `--break-system-packages`。 |
| 安装程序选错 Python | 安装前设置 `PYTHON`，例如 `curl -fsSL <https://raw.githubusercontent.com/HKUDS/nanobot/main/scripts/install.sh> |
| 可编辑源码安装未更新 | 在仓库根目录用开发环境的 Python 再次运行 `python -m pip install -e .`，然后检查 `python -m nanobot --version` 或 `nanobot --version`。 |
| 缺少 WebUI 构建工具 | 只有开发 WebUI 时才需要这些工具。发行包已包含构建好的 WebUI。 |

## 配置问题

默认配置路径：

```text
~/.nanobot/config.json
```

默认工作区路径：

```text
~/.nanobot/workspace/
```

未指定路径时，`nanobot status` 读取默认配置。排查多个实例时，状态检查和运行命令使用相同的 `--config`、`--workspace`：

```bash
nanobot status --config ./bot-a/config.json --workspace ./bot-a/workspace
nanobot agent --config ./bot-a/config.json --workspace ./bot-a/workspace -m "Hello"
nanobot gateway --config ./bot-a/config.json --workspace ./bot-a/workspace
```

| 现象 | 检查方法 |
| --- | --- |
| JSON 解析失败 | 检查逗号、大括号和引号。文档中的配置示例通常是需要合并的局部片段。 |
| 供应商未知或缺失 | 使用 `openrouter`、`anthropic`、`openai`、`ollama`、`vllm`、`lm_studio` 等注册名称，或在 `providers` 下定义自定义 OpenAI 兼容供应商，并在当前预设中引用完全相同的键名。 |
| 不确定该用 snake\_case 还是 camelCase | 两者都接受。文档使用 camelCase，与 nanobot 写出的 `apiKey`、`modelPresets`、`intervalS` 等字段一致。 |
| 环境变量错误 | `${VAR_NAME}` 在启动时解析，运行 nanobot 前先设置变量。 |
| 修改配置后没有变化 | 重启 `nanobot gateway`，常驻进程在启动时读取配置。 |

修改后先检查本地就绪状态：

```bash
nanobot status
```

补充缺失的默认项并保留已有设置：

```bash
nanobot onboard --refresh
```

也可以运行 `nanobot onboard`，在交互菜单中选择保留当前值、合并缺失默认项的刷新选项，而不是重置。

## 供应商与模型问题

先在命令行测试：

```bash
nanobot agent -m "Hello!"
```

对照[供应商与模型](../use-nanobot/providers-and-models.md)检查设置。需要具体配置示例时，查看[供应商配置手册](../use-nanobot/provider-cookbook.md)。

| 现象 | 常见原因或处理方式 |
| --- | --- |
| 401、unauthorized、invalid API key | 密钥缺失、过期、包含多余空格，或放在错误的供应商键下。 |
| Model not found | 模型 ID 属于另一个供应商或网关。 |
| 无法推断供应商 | 明确设置当前预设的 `modelPresets.<name>.provider`，不要用 `"auto"`；旧式直接配置则设置 `agents.defaults.provider`。 |
| 本地模型连接被拒绝 | Ollama、vLLM、LM Studio 等服务未运行，或 `apiBase` 指向错误端口。 |
| Bedrock 验证错误 | 检查 AWS 区域、凭据、模型访问权、模型 ID，以及模型是否支持 Converse。 |
| OAuth 供应商失败 | 运行对应登录命令：`openai-codex`、`xai-grok` 或 `github-copilot`，通常加上 `--set-main`。 |
| Codex OAuth 需要代理 | 登录前在 **Settings → Advanced → Shared proxy** 设置地址，并为 OpenAI Codex 开启 **Use proxy**。配置文件中使用 `network.proxy` 和 `providers.openaiCodex.useProxy: true`，覆盖登录、令牌刷新和 Codex API 请求。 |
| Codex 登录运行在远程或无界面机器 | 在本地浏览器登录 ChatGPT；localhost 回调页无法打开时，将地址栏中完整的 `http://localhost:1455/auth/callback?...` 粘贴到 WebUI 对话框。命令行用户在本地打开打印的地址，再将同一回调地址粘回终端。 |
| Codex 登录运行在 Docker | 用 `docker run -it` 启动容器，为 OAuth 流程保留交互终端。 |
| Codex 提示 ChatGPT 账号不支持某模型 | 使用供应商 `openai_codex` 和 `openai-codex/gpt-5.6-sol` 这样的 Codex 模型，不要使用直接 API 的 `openai/...` 前缀。 |
| `providers.openai_codex` 与内置供应商冲突 | `providers` 下只保留规范键 `openaiCodex`，删除重复的 `openai_codex`；模型预设中的 `provider` 值仍是 `openai_codex`。 |
| xAI OAuth 需要代理 | 登录前设置 `network.proxy` 和 `providers.xaiGrok.useProxy: true`，或在设置中配置共享地址并开启该供应商的代理开关。这覆盖 OAuth 发现、令牌交换与刷新、Grok 订阅请求。 |
| xAI 登录运行在远程或无界面机器 | 在本地浏览器完成登录；回环重定向无法到达服务器时，将最终地址粘贴到 WebUI 对话框。命令行中交互运行 `nanobot provider login xai-grok`，在其他设备打开打印的地址，再按提示粘贴回调地址或授权码。 |
| xAI 返回 403 或提示无订阅访问权 | 确认登录账号拥有符合条件的 X Premium / Grok 订阅，再运行 `nanobot provider login xai-grok`。此供应商不使用 xAI API 密钥或 X Developer OAuth。 |
| xAI 返回 400 `invalid-argument` | 阅读错误附带的限长 `Response body`。只有模型目录声明 `supportsBackendSearch` 时才发送托管 `x_search`；`grok-4.5` 本身是有效模型 ID。 |
| xAI 更新后模型或 X Search 不再可用 | 此集成遵循 Grok Build 的公开 OAuth/代理客户端契约；上游修改契约后需更新 nanobot。 |

### Codex 证书验证错误

证书不受信任、过期或主机名不匹配时，Codex 模型请求会失败，nanobot 不会关闭验证后重试；WebSocket 回退到 HTTP 时也一样。检查网关机器时间和网络或代理的证书链。如组织要求私有 CA，请向管理员获取可信 PEM 证书包，在启动网关前设置 `SSL_CERT_FILE`；也支持指向 OpenSSL 兼容证书目录的 `SSL_CERT_DIR`。这些设置适用于有无显式 Codex 代理的模型请求，不会改变代理路由，也不配置 OAuth 登录和模型目录传输；后两者应使用管理员批准且保留可信证书链的网络路径。不要信任未知错误页提供的证书或禁用验证。重复登录不能修复证书错误，此类失败也不会删除聊天或凭据。

### 本地 token 估算

网关在后台加载备用分词器，默认缓存在当前配置目录旁的 `cache/tiktoken`；设置了 `TIKTOKEN_CACHE_DIR` 或 `DATA_GYM_CACHE_DIR` 时使用对应目录。加载期间或失败后，聊天使用 UTF-8 字节估算；重启后重试加载。估算值可能与模型实际用量不同。

## Langfuse 问题

Langfuse 追踪是可选功能，通过环境变量配置。

| 现象 | 检查方法 |
| --- | --- |
| `LANGFUSE_SECRET_KEY is set but langfuse is not installed` | 在运行 nanobot 的同一 Python 环境安装 `langfuse`，然后重启进程。 |
| 没有追踪记录 | 启动前设置 `LANGFUSE_SECRET_KEY`、`LANGFUSE_PUBLIC_KEY` 和 `LANGFUSE_BASE_URL`。 |
| 项目或区域错误 | 确认密钥对和 `LANGFUSE_BASE_URL` 来自同一 Langfuse 项目与区域。 |
| 只有部分供应商有记录 | 追踪覆盖 OpenAI 兼容调用和 Codex OAuth 供应商；其他原生供应商可能不使用这两条客户端路径。 |

配置命令见 [Langfuse 可观测性](../use-nanobot/configuration.md#langfuse-observability)。

## 网关问题

WebUI、聊天应用、Heartbeat、Dream 和长期渠道连接都需要运行 `nanobot gateway`。

| 入口 | 默认地址 |
| --- | --- |
| 网关健康检查 | `http://127.0.0.1:18790/health` |
| WebUI/WebSocket 渠道 | `http://127.0.0.1:8765` |

查看详细日志：

```bash
nanobot gateway --verbose
```

| 现象 | 检查方法 |
| --- | --- |
| 端口被占用 | 根据冲突入口调整 `gateway.port`、`channels.websocket.port` 或对应命令的 `--port`。 |
| 在 `18790` 打开 WebUI 没有可用页面 | 改为 `8765`；`18790` 是健康检查端口。 |
| 配置变化被忽略 | 重启网关。 |
| 启动停在 `Installing optional feature` | 已启用的渠道缺少 Python 依赖，见[可选渠道依赖安装缓慢](#slow-optional-channel-dependency-installation)。 |
| Heartbeat 不运行 | 保持网关运行，在 `<workspace>/HEARTBEAT.md` 的 `## Active Tasks` 下添加任务，并确认 `gateway.heartbeat.enabled` 为 true。 |
| 切换工作区后定时任务消失 | 任务按工作区存放于 `<workspace>/cron/jobs.json`，检查当前工作区是否正确。 |

### 可选渠道依赖安装缓慢

加载已启用渠道前，网关会检查渠道清单声明的依赖。通常 CLI 或 WebUI 在启用渠道时已安装它们；启动时补装是恢复路径，用于手改配置、升级或重建 uv/pipx 环境后依赖缺失的情况。网关会等待安装完成，不会静默跳过已启用的渠道。依赖存在后，后续启动不再安装。

访问 PyPI 缓慢时，可配置可信的软件包索引。即使 nanobot 通过 uv 安装，依赖安装程序也遵循 `PIP_INDEX_URL`：

```bash
PIP_INDEX_URL=https://your-trusted-mirror.example/simple nanobot gateway
```

对于 `nanobot gateway install-service` 创建的 systemd 用户服务，添加覆盖配置：

```bash
systemctl --user edit nanobot-gateway.service
```

```ini
[Service]
Environment="PIP_INDEX_URL=https://your-trusted-mirror.example/simple"
```

然后重新加载并重启：

```bash
systemctl --user daemon-reload
systemctl --user restart nanobot-gateway.service
```

系统级或自定义服务使用 `sudo systemctl edit <unit>`。只使用可信组织运营的 HTTPS 索引，不要把索引凭据写进命令或日志。

## WebUI 问题

运行 `nanobot webui` 准备本地 WebSocket 渠道并打开浏览器，然后在 **Settings → Models** 完成模型设置。

手动配置 WebSocket

发行包中的 WebUI 由 WebSocket 渠道提供。最小配置：

```json
{
  "channels": {
    "websocket": {
      "enabled": true
    }
  }
}
```

运行：

```bash
nanobot gateway
```

打开：

```text
http://127.0.0.1:8765
```

首次访问时，复制 `nanobot webui` 打印的完整登录链接，包括 `#` 后的片段。WSL 中无法自动打开浏览器时，在 Windows 浏览器打开该链接。普通页面地址不能让新浏览器自动登录。

从其他设备访问时，将 WebSocket 渠道绑定到 `0.0.0.0`，并配置 `token` 或 `tokenIssueSecret`。没有这两项时，渠道拒绝公开绑定。

| 现象 | 检查方法 |
| --- | --- |
| 刷新或重连后临时聊天消失 | 这是预期行为。临时聊天只存在于当前 WebUI 连接，不保存到历史或记忆。需要保留内容时使用普通话题。 |
| 从 skills.sh 安装时提示需要 `npx` | 在网关机器安装带有 `npx` 的 Node.js，或选择不依赖 `npx` 的 SkillHub 技能。 |
| 远程浏览器提示禁止安装技能 | 从网关同机的 WebUI 安装。只有私有部署中每位已认证用户都可信、可以安装第三方技能指令或脚本时，才明确启用 `tools.webuiAllowRemotePackageInstall`。 |

局域网设置见 [WebUI：局域网访问](../getting-started/webui.md#lan-access)。前端开发见 [WebUI 开发说明](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/webui/README.md)。

## 聊天应用问题

排查前先执行：

```bash
nanobot agent -m "Hello!"
nanobot channels status
nanobot gateway
```

| 现象 | 检查方法 |
| --- | --- |
| 机器人不回复 | 网关未运行、渠道未启用，或机器人/应用令牌错误。 |
| 未知发送者被忽略 | 配置 `allowFrom`、配对或渠道专用允许列表。 |
| Telegram 配置已保存，但实时检查无法完成 | 令牌已保存。确认网关能访问 `api.telegram.org`。如需代理，先在 **设置 → 高级 → 共享代理** 配置地址，再启用 **应用 → 聊天平台 → Telegram → 高级 → 使用代理**。代理必须能从运行网关的机器访问。 |
| Telegram 拒绝令牌 | 从 BotFather 复制当前令牌或重新生成。 |
| Telegram 收不到消息 | 确认渠道启用、网关运行，发送者已配对或位于 `allowFrom`。 |
| Discord 没有回复 | 启用 Message Content intent，并以所需权限邀请机器人。 |
| WhatsApp 或微信登录过期 | 重新运行 `nanobot channels login whatsapp` 或 `nanobot channels login weixin`。 |
| 聊天应用正常，但 WebUI 不正常 | 供应商和网关可能已正常，单独排查 WebSocket 渠道。 |

各渠道的设置步骤见[聊天应用](../getting-started/chat-apps.md)。

## 工具与工作区问题

| 现象 | 检查方法 |
| --- | --- |
| 文件访问被拒绝 | 检查 `tools.restrictToWorkspace` 和目标文件是否位于当前工作区。 |
| Docker 中 shell 命令失败 | 沙箱可能需要 Linux capabilities，见[部署](deployment.md)。 |
| 网页抓取被阻止 | SSRF 防护会阻止不安全目标，仅对可信私网使用 `tools.ssrfWhitelist`。 |
| MCP 工具缺失 | 检查 `tools.mcpServers`、服务器启动命令、环境变量和工具允许列表。 |
| 找不到生成文件 | 检查当前工作区及渠道媒体目录。 |

## 记忆与会话问题

| 现象 | 检查方法 |
| --- | --- |
| 对话上下文不对 | 确认当前工作区和会话。WebUI 聊天与聊天应用线程可能使用不同会话。 |
| 记忆没有立即更新 | Dream 定期整理；近期对话仍保留在会话历史中。 |
| 修改 `--config` 后会话消失 | 会话位于 `<config-dir>/sessions/<workspace-id>/`。使用原配置路径，或停止 nanobot 后把该 `sessions/` 目录复制到新配置目录。 |
| 移动工作区后会话消失 | 移动和备份时保留 `.nanobot/workspace-id`。丢失时先从备份恢复该标记，再启动。 |

## 求助时提供什么

提交问题时提供：

- 安装方式及 `nanobot --version`；
- 操作系统与 Python 版本；
- 实际运行的命令；
- 相关 `nanobot status` 输出；
- 已脱敏的配置片段，尤其是供应商、模型、渠道和工具设置；
- `nanobot gateway --verbose` 日志；
- `nanobot agent -m "Hello!"` 是否成功。

不要在公开问题中粘贴真实 API 密钥、机器人令牌、OAuth 令牌或私人聊天 ID。

发现文档错误、过期命令或不清楚的步骤时，请[提交问题](https://github.com/HKUDS/nanobot/issues)。
