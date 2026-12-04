# 新手设置

如果你以前没用过终端、API Key 或 JSON 配置文件，这篇指南就是为你准备的。现在只完成一件事：在浏览器里给 nanobot 发一句话，并收到回复。你不需要先理解它的架构，也不用手动修改配置文件。

## 开始前需要准备什么

- 一台 Windows、macOS 或 Linux 电脑。
- Python 3.11 或更高版本。
- 一个可以运行 AI 模型的账号或服务地址。
- 该服务要求的 API Key、登录方式、服务地址和模型名称。Ollama 等本地模型可能不需要 API Key。

API Key 和密码一样敏感，不要放进 issue、截图、聊天消息或公开配置文件中。

## 先认识几个词

| 名称 | 含义 |
| --- | --- |
| 终端 | 可以粘贴命令并按回车执行的文字窗口 |
| 命令 | 在终端中输入的一条操作指令 |
| Provider | 负责运行 AI 模型的在线服务或本地服务器 |
| 模型 ID | Provider 要求填写的准确模型名称 |
| API Key | 允许软件调用 Provider 的秘密凭据 |
| 向导 | 通过一问一答完成设置的菜单 |
| WebUI | 在浏览器中使用 nanobot 的本地页面 |

## 1. 安装 Python

如果电脑上还没有 Python 3.11 或更高版本，请前往 [python.org](https://www.python.org/downloads/) 下载。Windows 安装程序如果显示 **Add python.exe to PATH**，请勾选。

打开终端：

| 系统 | 打开方式 |
| --- | --- |
| Windows | 按 `Win`，输入 `PowerShell`，打开 Windows PowerShell |
| macOS | 按 `Command+Space`，输入 `Terminal`，按回车 |
| Linux | 在应用菜单中搜索 Terminal 或“终端” |

检查 Python：

```bash
python --version
```

结果应以 `Python 3.11` 或更高版本号开头。如果找不到命令，先关闭并重新打开终端。macOS/Linux 也可以试 `python3 --version`，Windows 可以试 `py --version`。

## 2. 准备模型信息

有聊天网站的账号，不代表 nanobot 就能调用该服务。请先确定使用哪个 AI 服务、nanobot 如何登录（通常是 API Key，有时是受支持的登录流程），以及服务要求的准确模型名称。检查服务价格和账号可用模型。有的服务还要求填写 URL，请只使用其文档提供的地址。

还没有 Provider 时，可以参考下面的 API 方案：

1. 在 [OpenRouter](https://openrouter.ai/) 创建账号。
2. 打开 [API Key 页面](https://openrouter.ai/settings/keys)创建密钥。妥善保存，稍后粘贴到 nanobot 的 Provider 表单。
3. 在[模型目录](https://openrouter.ai/models)中选一个模型，检查价格和账号要求，复制模型 ID。文件或工具任务应选择支持工具调用的模型，详见[官方快速开始](https://openrouter.ai/docs/quickstart)。
4. 在下文第 4 步中，添加内置 **OpenRouter** Provider，填入密钥、保留默认端点，再选择刚才的模型。这只是一个选项，不是必须使用的服务。

要在自己的电脑上运行模型，请改用 [Ollama 配置方案](../use-nanobot/provider-cookbook.md#recipe-ollama-local-model)。公司管理的服务，请向管理员获取连接信息。

已有 Provider 时，请准备：

1. Provider 或公司服务的名称。
2. API Key（如果需要）。
3. 服务文档给出的 Base URL（如果有）。
4. 账号有权使用的模型 ID。

Provider、凭据、服务地址和模型必须匹配。例如，一个 Provider 的 API Key 通常不能调用从另一个 Provider 文档复制的模型名称。

## 3. 安装 nanobot

复制对应系统的命令，粘贴到终端并按回车，只复制代码块内的文字。

**macOS / Linux**

```bash
curl -fsSL https://raw.githubusercontent.com/HKUDS/nanobot/main/scripts/install.sh | sh
```

**Windows PowerShell**

```powershell
irm https://raw.githubusercontent.com/HKUDS/nanobot/main/scripts/install.ps1 | iex
```

安装程序将稳定版 nanobot 下载到独立 Python 环境。全新的本地桌面安装随后会启动 WebUI 并打开浏览器，首次运行可能需要几分钟，请保持终端开启。终端会打印实际运行 nanobot 的完整命令；之后若找不到 `nanobot`，请复用整条命令，不要换成其他 Python 命令。

如果组织禁止运行下载的安装脚本，请使用[其他安装方式](quick-start.md#other-install-methods)，或先让管理员审查脚本。

## 4. 在 WebUI 配置模型

在浏览器打开 **Settings → Models**，然后：

1. 选择 **New preset** 并取一个名称。如果出现 **Convert to presets**，先选择它。
2. 打开 **Provider**，选择提供商。要添加新的，选择同一菜单中的 **Add provider**，填写并保存连接信息，或完成登录。
3. 从列表选择模型，或输入账号有权使用的模型 ID。
4. 选择 **Save**。

像保护密码一样保护 API Key，不要放进截图或支持请求中。

安装结束后没有打开浏览器，但 `nanobot` 已可用时，运行：

```bash
nanobot webui
```

终端找不到 `nanobot` 时，请找到安装器打印的完整命令，将末尾参数改为 `webui`。它使用持久安装中的 Python 解释器，不是临时工具环境。

SSH、无桌面环境、已有配置或旧版本安装，可能改为打开终端向导。此时选择 **Quick Start**，按提示操作。

## 5. 收到第一条回复

等待启动摘要。浏览器没有自动打开时，将终端打印的完整登录链接复制到浏览器，包括 `#` 后的全部内容。单独的 `http://127.0.0.1:8765` 地址不能让新浏览器登录。链接含有凭据，请保密。全新的官方安装器环境会在后台持续运行；如果启动器仍在前台保持连接，请保留该终端窗口。

发送：

```text
Hello!
```

收到正常回复就说明设置完成，具体回复内容不重要。

首次运行的地址只属于这台电脑，不会自动开放给局域网其他电脑。

## 6. 一次添加一项能力

选一个接下来的目标，在当前对话直接询问 nanobot，例如：“我已经能使用 WebUI，帮我连接 Telegram，只允许我的账号访问。”内置 `nanobot-document` 技能可用且已启用时，nanobot 可以查阅随安装附带的文档来指导操作。直接请求该技能的方法见[继续与 nanobot 对话](quick-start.md#continue-with-nanobot)。

也可以使用下列控件和指南自行操作。每次添加一项能力，测试通过后再继续：

| 目标 | 操作 |
| --- | --- |
| 更换 AI 模型 | 打开 **Settings → Models** |
| 添加 Provider 凭据 | 打开 **Settings → Models → Provider → Add provider** |
| 连接 Telegram、Discord、Slack、飞书、微信或其他聊天应用 | 打开侧栏 **应用 → 聊天平台**，选择平台并按步骤连接 |
| 添加工具集成 | 打开 **Apps**，选择 App 或 MCP 集成 |
| 设置提醒或定时任务 | 在目标对话里提出请求，再到 **Automations** 管理 |
| 处理项目文件 | 先完成[第一个文件任务](#your-first-file-task)，再阅读[工作区与访问权限](webui.md#workspace-and-access) |

这些步骤对应 nanobot 0.4.2。**应用 → 聊天平台** 位于侧栏，[聊天应用指南](chat-apps.md)提供各平台步骤。实际安装不同，请检查 `nanobot --version`，从版本菜单选择对应文档。

部分运行设置需要重启。使用 WebUI 提供的重启动作；后台 gateway 也可用 `nanobot gateway restart`。前台保持连接的按需启动器，先按 `Ctrl+C`，再运行 `nanobot webui`。

聊天平台的账号、机器人、令牌和权限要求见[聊天应用指南](chat-apps.md)。本地模型和各 Provider 的设置方案见 [Provider 配置手册](../use-nanobot/provider-cookbook.md)。

## 第一个文件任务

1. 创建练习文件夹，例如 `Documents/nanobot-practice`，放入一份简短文本文件的副本。首次练习请将原件保存在别处。
2. 在 WebUI 新建话题，打开工作区文件夹选择器，选中该目录并点击 **Confirm**。选择 **Default Permission**，将通常的文件和命令操作限制在所选工作目录内。
3. 请求：“读取 notes.txt，在这个文件夹中写一份简短总结 summary.md。”将 `notes.txt` 替换成自己的文件名，然后在所选目录打开 `summary.md`。

工作区选择的是运行 nanobot 的那台机器上的文件夹。附加文件会将该文件交给对话，但不会改变工作区。PDF 和 Office 文件见[文件工具](webui.md#apps)。

之后可回到已保存话题继续工作。新话题或不同项目目录不会创建独立的长期记忆；需要分开保存偏好的客户，请使用[独立实例](../advanced/multiple-instances.md)。

## 遇到问题时

逐条运行：

```bash
nanobot --version
nanobot status
nanobot agent -m "Hello!"
```

| 现象 | 常见原因 |
| --- | --- |
| `nanobot: command not found` | 复用安装器打印的完整 nanobot 命令，它指向包含软件包的独立环境 |
| `401`、unauthorized 或 invalid API key | 密钥错误、过期或属于另一个 Provider |
| Model not found | 模型 ID 拼错，或账号无权访问该模型 |
| 浏览器未打开 | 复制启动器打印的完整登录链接，包括 `#` 后的片段；启动器仍在前台连接时，保留终端 |
| 浏览器能打开，但消息失败 | 用 `nanobot agent -m "Hello!"` 区分模型问题和 WebUI 问题 |
| 设置已保存却没生效 | 重启 nanobot，让运行进程重新加载配置 |

求助时提供操作系统、`nanobot --version`、`nanobot status`、实际运行的命令和完整错误。发送前移除所有 API Key、机器人令牌、密码、OAuth 令牌和私有账号 ID。

更多有序排查步骤见[故障排查指南](../advanced/troubleshooting.md)。

## 以后如何打开 nanobot

运行：

```bash
nanobot webui
```

全新的官方安装器环境会启动后台 gateway，并将终端控制权交还给你。关闭浏览器不会停止它。使用 `nanobot gateway status`、`logs`、`restart` 和 `stop` 管理，并以该实例打印的完整命令为准。其他安装方式保留前台按需启动行为，请保持启动器打开，或在设置完成后显式使用 `nanobot webui --detach`。最后一个保持连接的客户端退出时，会停止按需 gateway，不会停止后台 gateway。各安装方式的说明见[更新与恢复](../advanced/updating.md)。
