# 快速开始

这篇指南只做一件事：让 nanobot 在浏览器里正常回复你。在这条流程成功之前，先不要添加聊天应用、MCP 服务器、备用模型或部署配置。

如果你不熟悉终端、Python 或 API Key，请使用[零基础入门](start-without-technical-background.md)，那里会逐步解释术语和界面。

本指南对应 nanobot 0.4.2。下面的安装器会安装最新稳定版。安装后用 `nanobot --version` 核对版本；如果使用其他版本，请从版本菜单选择对应文档。

## 准备条件

- Python 3.11 或更新版本。
- 一个可用的受支持 AI Provider、企业接口或本地模型服务器。
- 该服务要求的凭据、接口地址和模型 ID。Ollama 等本地 Provider 可能不需要密钥。

官方平台安装包包含 WebUI 和匹配的原生 TUI，支持 macOS 13+（Apple Silicon 和 Intel）、glibc 2.17+ Linux（ARM64 和 x64）以及 Windows x64，不需要前端构建工具。其他平台可以使用 WebUI 或 `nanobot --classic`，详见[终端要求](../use-nanobot/cli-reference.md#agent-cli)。源码安装需要 Git，并使用 nanobot 按需下载的 Bun。

## 1. 安装 nanobot

推荐的安装器不会把 nanobot 装进系统 Python 环境。在全新的本地桌面安装中，安装完成后会启动 WebUI。

**macOS / Linux**

```bash
curl -fsSL https://raw.githubusercontent.com/HKUDS/nanobot/main/scripts/install.sh | sh
```

**Windows PowerShell**

```powershell
irm https://raw.githubusercontent.com/HKUDS/nanobot/main/scripts/install.ps1 | iex
```

全新安装会使用 `~/.nanobot/venv` 下的独立环境，即使 PATH 中已有 uv 或 pipx 也是如此。已有安装会保留原来的管理方式；当前激活的普通虚拟环境仍是明确指定的安装目标，不会被接管。安装器会安装 PyPI 稳定版，并打印启动 nanobot 所用的完整命令。如果 `nanobot` 不在 `PATH` 中，后面的步骤请使用这条完整命令。

如果希望先检查脚本，可以打开 [`install.sh`](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/scripts/install.sh) 或 [`install.ps1`](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/scripts/install.ps1)。

## 2. 配置模型

等待安装和启动完成。浏览器会打开本地 WebUI，进入 **Settings → Models**：

1. 选择 **New preset**，为预设命名。如果界面显示 **Convert to presets**，先选择它。
2. 打开 **Provider**，选择模型服务。需要新增时，从同一菜单选择 **Add provider**，填写并保存连接信息，或完成登录。
3. 从列表选择模型，或输入你的账号可用的模型 ID。
4. 选择 **Save**。

WebUI 启动器会创建或更新以下内容：

| 路径 | 用途 |
| --- | --- |
| `~/.nanobot/config.json` | Provider、模型、WebUI、渠道、工具和运行时设置 |
| `~/.nanobot/workspace/` | 记忆、技能、自动化和生成的文件 |
| `~/.nanobot/sessions/<workspace-id>/` | 存放在工作区之外的近期会话记录；移动工作区后，该 ID 保持不变 |

如果安装器没有打开浏览器，运行：

```bash
nanobot webui
```

SSH、无头环境、已有配置和旧版本安装仍可使用终端设置流程：

```bash
nanobot onboard --wizard
```

## 3. 检查配置

```bash
nanobot status
```

确认以下结果：

- **Config** 和 **Workspace** 显示勾选状态。
- 显示的是你选择的模型或预设。
- 该模型使用的 Provider 已配置。

其他大多数 Provider 显示 `not set` 是正常的。这个命令检查本地设置，不会调用模型。

## 4. 收到第一条回复

如果安装器启动的 WebUI 已经停止，再运行一次 `nanobot webui`。首次启动的 WebUI 绑定在 localhost，网络上的其他设备无法访问。

发送：

```text
Hello!
```

收到正常的助手回复就算成功。这说明 nanobot 可以读取配置、连接所选模型、使用工作区并提供浏览器界面。

官方安装器创建的全新环境会启动持久网关：关闭浏览器或终端不会停止它。其他安装方式仍保留按需运行的生命周期，除非你明确使用 `nanobot webui --detach` 或下面的网关命令。附加到按需网关的启动器必须保持打开；最后一个本地客户端关闭时，该网关也会停止。

启动或检查持久网关：

```bash
nanobot gateway --background
nanobot gateway status
```

使用 `nanobot gateway logs`、`restart` 和 `stop` 管理这个后台网关。

## 仅使用终端检查

如果不想打开浏览器，或需要判断问题是否只出在 WebUI，可以直接发送一条消息：

```bash
nanobot -m "Hello!"
```

然后启动交互式终端对话：

```bash
nanobot
```

交互模式下，`Enter` 发送，`Shift+Enter` 换行，`Ctrl+J` 是通用的备用换行方式。nanobot 工作时，`Enter` 会立即发送，`Tab` 会等当前回复完成后再发送，macOS 的 `Option+Up`（Windows/Linux 的 `Alt+Up`）可编辑最近一条等待中的消息。使用 `exit`、`/exit`、`:q` 或 `Ctrl+D` 退出。

## 继续与 nanobot 对话

收到第一条回复后，在同一对话里描述下一个目标。内置的 `nanobot-document` 技能可以查阅随安装附带的文档，解释功能、指导配置或排查问题。说明你在哪里使用 nanobot，以及哪些步骤已经成功，例如：

- “我已经能使用 WebUI 了，帮我连接 Telegram，只允许我自己的账号访问。”
- “解释一下，新建 Topic 或切换项目后，哪些内容仍然共享。”
- “第二个模型预设提示认证失败，帮我判断应该检查哪项设置。”

要明确调用文档技能，可以发送：

```text
$nanobot-document Explain how sessions, workspaces, and memory relate in this installation.
```

这需要支持工具调用的模型，并在 **应用 → 技能 → Installed** 中启用 `nanobot-document` 技能。需要凭据时，在对应的设置表单里填写。如果安装的版本没有该技能，或你更喜欢自己阅读，可以选择下面的指南。每次只添加一项能力，确认成功后再继续：

| 目标 | 建议路径 |
| --- | --- |
| 用本地文件试一次 Agent 任务 | [搭建个人 AI 智能体](../guides/build-a-personal-ai-agent.md#minimal-working-example) |
| 了解会话、工作区、工具和访问模式 | [WebUI 指南](webui.md) |
| 连接聊天平台 | 打开 **应用 → 聊天平台**，再按[聊天应用](chat-apps.md)准备平台要求的内容 |
| 更换或添加模型 | 打开 **Settings → Models**，在 [Provider 配置手册](../use-nanobot/provider-cookbook.md)查找示例 |
| 添加网页搜索、语音或图像生成 | 使用对应的 WebUI 设置页，高级字段见[配置参考](../use-nanobot/configuration.md) |
| 添加 App 或 MCP 集成 | 打开 **Apps**，或阅读[配置 MCP 工具](../guides/configure-mcp-tools.md) |
| 安排智能体稍后执行工作 | 阅读[自动化](../use-nanobot/automations.md) |
| 持续运行或远程使用 | 阅读[部署](../advanced/deployment.md) |
| 通过代码集成 | 使用 [Python SDK](../advanced/python-sdk.md) |

## 其他安装方式

选择一种方式安装，然后继续[配置模型](#2-configure-your-model)。

**uv**

```bash
uv tool install nanobot-ai
nanobot webui
```

**虚拟环境中的 pip**

```bash
python -m pip install nanobot-ai
nanobot webui
```

如果 pip 提示 `externally-managed-environment`，使用推荐安装器、`uv tool install nanobot-ai`、`pipx install nanobot-ai`，或创建虚拟环境。不要强行安装到系统环境。

**当前源码**

克隆仓库并以可编辑模式安装。nanobot 会下载固定版本的 Bun 运行时，用于运行与该检出版本匹配的 TUI；不需要 Node。

```bash
git clone https://github.com/HKUDS/nanobot.git
cd nanobot
python -m venv .venv
```

在 macOS/Linux 使用 `source .venv/bin/activate`，在 Windows PowerShell 使用 `.venv\Scripts\Activate.ps1` 激活环境，然后运行：

```bash
python -m pip install -e .
nanobot webui
```

源码方式跟随当前 `main`，可能比已发布的软件包更新。可编辑安装让 Python 直接使用检出的源码；`nanobot` 通过 Bun 运行 `tui/`，而 `nanobot webui` 会在打包资源过期时自动重新构建 `webui/`。正常使用的命令与稳定版相同。开发细节见 [`../CONTRIBUTING.md`](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/CONTRIBUTING.md)。

如果终端找不到 `nanobot`，使用安装器打印的完整命令，或从已有安装中运行 Python。对于 uv 或 pipx，请用原管理器定位环境，不要另起临时工具环境来管理已有安装。官方安装器的默认路径如下：

```bash
~/.nanobot/venv/bin/python -I -m nanobot --version
```

Windows PowerShell：

```powershell
& "$HOME\.nanobot\venv\Scripts\python.exe" -I -m nanobot --version
```

把 `--version` 替换为 `webui`、`onboard --wizard` 或所需参数。只有当前 Python 属于已有安装环境时，才直接使用 `python -m nanobot`。

## 手动配置备用路径

手动配置

仅在设置向导不可用，或你明确选择自行管理 JSON 时使用。先运行 `nanobot onboard`，再把 Provider 和命名模型预设合并到 `~/.nanobot/config.json`。

通用的 OpenAI 兼容配置结构如下：

```json
{
  "providers": {
    "custom": {
      "apiKey": "${PROVIDER_API_KEY}",
      "apiBase": "https://api.example.com/v1"
    }
  },
  "modelPresets": {
    "primary": {
      "provider": "custom",
      "model": "model-id-from-your-provider"
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "primary"
    }
  }
}
```

一起替换 Provider、接口地址和模型。不要把一个服务的凭据与另一个服务的模型 ID 混用。托管、OAuth、企业和本地服务示例见 [Provider 配置手册](../use-nanobot/provider-cookbook.md)，精确字段见[配置参考](../use-nanobot/configuration.md)。

## 更新

打开 **Settings → About → Update**。受支持的安装方式可以在这里更新并重启；其他安装方式会显示原包管理器或部署方式的操作说明。Preview 选择、备份和恢复见[升级与恢复](../advanced/updating.md)。不要为了绕过错误而更换安装方式。

普通 Python 虚拟环境也可以使用 [CLI 更新器](../use-nanobot/cli-reference.md#updating)：

```bash
nanobot update --check
nanobot update
```

先停止受影响的进程并备份配置和数据；更新后重启并核对实际运行版本。源码检出需要保留本地修改，并遵循[开发说明](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/CONTRIBUTING.md)。

## 第一条回复失败时

不要一次更改多项设置。先运行：

```bash
nanobot --version
nanobot status
nanobot agent -m "Hello!"
```

| 现象 | 先检查什么 |
| --- | --- |
| `nanobot: command not found` | 使用[其他安装方式](#other-install-methods)中介绍的完整命令或对应安装方式的启动器 |
| JSON 解析错误 | 检查逗号和括号；文档示例通常是片段，不是完整文件 |
| `401` 或 API Key 无效 | 确认所选 Provider 与密钥匹配，并去掉意外空格 |
| 找不到模型 | 使用当前预设所选 Provider 提供、且账号有权限使用的模型 ID |
| CLI 正常，但 WebUI 无法打开 | 使用端口 `8765`，不是网关健康检查端口 `18790` |
| WebUI 正常，但聊天应用不回复 | 检查 **应用 → 聊天平台**，再运行 `nanobot channels status` |

如果仍不清楚原因，按顺序继续阅读[故障排查](../advanced/troubleshooting.md)。
