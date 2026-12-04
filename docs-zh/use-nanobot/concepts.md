# 核心概念

修改进阶设置前，可以先通过本页了解 nanobot 各部分如何配合，无需先读源码。

需要进一步了解源码职责与扩展点时，再阅读[架构文档](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/docs/architecture.md)。

## 运行结构

nanobot 以一个小型核心循环为中心，提供多个使用入口：

| 部分 | 职责 |
| --- | --- |
| 智能体 | 接收消息，选择对话和模型，按需调用已启用的工具，并准备回复 |
| 模型服务商 | OpenRouter、Anthropic、OpenAI、Bedrock、Ollama、vLLM 及其他 OpenAI 兼容 API 等模型后端 |
| 渠道 | CLI、WebUI/WebSocket、Telegram、Discord、Slack、飞书、微信、Email、Mattermost 等用户入口 |
| 工具 | 模型可调用的能力，包括文件、Shell、网络搜索与抓取、MCP、cron、图片生成和子智能体 |
| 记忆 | 在轮次之间保留有用上下文的工作区文件与会话历史 |
| 网关 | 连接已启用渠道、提供健康检查接口的常驻进程 |

单次测试可运行 `nanobot agent -m "Hello!"`，回复会输出到终端。需要常驻时，启动 `nanobot gateway`；它接收聊天应用或 WebUI 的消息，并把回复送回同一对话。

## 配置与工作区

默认实例位于 `~/.nanobot/` 下：

| 路径 | 用途 |
| --- | --- |
| `~/.nanobot/config.json` | 实例配置：服务商、默认模型、渠道、工具、网关、API 和运行选项 |
| `~/.nanobot/workspace/` | 智能体工作区：记忆、心跳任务、定时任务、技能和生成产物 |
| `~/.nanobot/sessions/<workspace-id>/` | 保存在智能体工作区之外的会话历史；不透明 ID 可跟随工作区移动 |

命令行参数可以分别覆盖配置和工作区：

```bash
nanobot onboard --config ./bot-a/config.json --workspace ./bot-a/workspace
nanobot agent --config ./bot-a/config.json --workspace ./bot-a/workspace -m "Hello"
nanobot gateway --config ./bot-a/config.json --workspace ./bot-a/workspace
```

配置文件决定 nanobot 可以使用什么；工作区保存该实例的智能体状态。

### 智能体工作区与项目工作区

配置中的工作区称为**智能体工作区**。WebUI 聊天还可以选择另一个**项目工作区**来处理特定仓库，而不移动智能体身份或持久状态。

| 资源 | 选择项目后的来源 |
| --- | --- |
| 项目指令 | 所选项目的 `AGENTS.md`；不会回退到智能体工作区的 `AGENTS.md` |
| 智能体资料 | 智能体工作区的 `SOUL.md` 与 `USER.md`；忽略项目中的同名文件 |
| 记忆和自定义技能 | 智能体工作区的 `memory/` 与 `skills/` |
| 相对文件路径和 Shell 工作目录 | 所选项目工作区 |

没有选择独立项目时，通常由同一个目录承担两种角色。选择项目只改变该聊天的工作上下文，不会创建第二个智能体，也不会移动配置的智能体工作区。

## 配置格式

`config.json` 同时接受 camelCase 和 snake\_case 键。文档使用 camelCase，因为 nanobot 写回配置时使用这类别名，例如 `apiKey`、`modelPresets`、`intervalS` 和 `maxToolResultChars`。

多数示例只是配置片段。应将它们合并到 `nanobot onboard` 创建的现有文件中；除非要重置实例，否则不要直接替换整个配置文件。

## 一轮任务如何执行

通常的一轮任务包括：

1. CLI、WebUI 或已连接的聊天应用收到你的消息。
2. nanobot 使用该对话的历史及当前聊天可以访问的文件准备请求。
3. 所选 AI 服务生成响应。如果需要已启用的工具，nanobot 执行工具并将结果交回模型。
4. nanobot 将回复保存在对话中，并通过原来的应用或渠道展示或发送。

无论消息来自 CLI、WebUI、Telegram、Discord 还是其他渠道，都遵循这条流程。

## CLI、网关、API 与 WebUI

| 入口 | 命令 | 用途 |
| --- | --- | --- |
| CLI 单次调用 | `nanobot agent -m "..."` | 首次运行检查、脚本和简短本地提问 |
| CLI 交互模式 | `nanobot agent` | 保留会话历史的终端聊天 |
| 网关 | `nanobot gateway` | 聊天应用、WebUI、心跳、Dream 和常驻服务 |
| WebUI | `nanobot webui` | 准备本地 WebUI、启动网关并打开浏览器工作台 |

浏览器使用通常从 WebUI 启动器进入，底层由网关维持 WebSocket 渠道和其他常驻服务。网关健康检查使用 `gateway.port`，默认 `18790`；浏览器 WebUI 默认使用 `8765`，不是健康检查接口提供的页面。

## 选择服务商与模型

先在 **Settings → Models** 配置主模型，再在聊天输入框选择其预设。下面的配置文件示例供通过部署管理配置的情况使用。

通常应通过 `agents.defaults.modelPreset` 选择具名的 `modelPresets` 条目。对于较旧或最简配置，直接填写 `agents.defaults.provider` 和 `agents.defaults.model` 仍会形成隐式的 `default` 预设。当前服务商按以下顺序解析：

1. 活动预设或隐式默认预设的服务商不是 `"auto"` 时，直接使用指定服务商。
2. 服务商为 `"auto"` 时，nanobot 尝试根据模型名、已配置的 API key、本地服务商基础 URL 或网关服务商推断。
3. OpenAI Codex、GitHub Copilot 等 OAuth 服务商要求先登录，并在活动预设中明确选择服务商和模型。

第一次配置时，建议在预设内明确指定服务商，便于排查问题：

手动配置

```json
{
  "modelPresets": {
    "primary": {
      "provider": "openrouter",
      "model": "anthropic/claude-opus-4.5"
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "primary"
    }
  }
}
```

实用示例见[服务商与模型](providers-and-models.md)，完整字段见[服务商配置参考](configuration.md#providers)。

## 渠道与会话

每个渠道把入站消息映射到会话键，让独立对话保留各自历史。WebUI 还支持多话题，以及按工作区保存的项目元数据。

全局共享会话已移除。原有共享数据不会被删除，也不会复制到每个聊天中。新会话按渠道和聊天独立保存。

## 记忆、会话与 Dream

nanobot 使用两种相关但不同的存储：

| 存储 | 位置 | 用途 |
| --- | --- | --- |
| 会话 | `<config-dir>/sessions/<workspace-id>/sessions.sqlite3` | 可重新放入上下文的近期对话轮次 |
| 记忆 | `<workspace>/memory/MEMORY.md` 和 `<workspace>/memory/history.jsonl` | 长期事实与整理后的历史 |

Dream 是周期性整理任务，读取积累的历史并更新工作区记忆，使有用信息在较短的会话重放范围之外仍能保留。

配置的工作区包含 `.nanobot/workspace-id` 文件，里面只有不透明的随机标识，不包含对话内容或凭据。备份工作区时请保留它：工作区重命名、移动或恢复后，nanobot 依靠它找到原来的外部会话命名空间。如果副本与原工作区同时使用，副本会获得新 ID，避免意外共享对话。

详细说明见[记忆](memory.md)。

## 应用与智能体插件

Agent Plugins 是可安装的软件包，用于向 nanobot 添加和管理能力，可包含以下一项或多项：

| 部分 | 作用 |
| --- | --- |
| Agent Plugin | 可打包技能、MCP 服务器或两者的安装包 |
| 技能 | 按需逐步加载，或通过 `$skill-name` 调用的工作流程指引 |
| MCP 服务器 | 向智能体暴露运行时工具 |
| CLI App | 本地管理的可执行程序，其适配器按插件方式打包和启用 |
| Apps | WebUI 中查看和管理这些能力的入口 |

原生服务商、渠道、内置工具、独立工作区技能，以及直接配置的 MCP 服务器，仍使用各自已有的扩展方式。用户操作见 [WebUI 应用](../getting-started/webui.md#apps)，软件包约定见 [Agent Plugins v1 配置](configuration.md#agent-plugins-v1)。

## 工具与安全

nanobot 可使用内置工具和通过 Apps 启用的工具，常见能力包括：

- 文件读取、写入、编辑与补丁。
- 可配置沙箱的 Shell 执行。
- 带 SSRF 检查的网络搜索与抓取。
- MCP 服务器。
- cron 提醒、本地触发器与心跳任务。
- 图片生成。
- 子智能体与运行时自检。

安全相关选项见[安全配置](configuration.md#security)。生产部署或共享聊天应用还应配置渠道访问控制，例如 `allowFrom`、配对或 WebSocket token。

## 子智能体

nanobot 可以把请求的一部分委派给子智能体，同时继续对最终答复负责。你可以在发起工作的对话中要求它检查进度、发送补充指令、等待结果或取消任务。取消一个任务不会停止其他任务。指令已送达只表示子智能体收到了，不表示已经执行。

后台任务将结果返回发起它的对话。不具备后台投递能力的单轮 CLI 和 SDK 调用，会等待委派结果。达到迭代上限的任务标记为未完成；取消、失败和未完成任务都会保留可用的部分结果。

使用 `/stop` 可停止当前会话及其子智能体，不影响其他会话。某些操作需要时间才能停止；取消不会撤销已经修改的文件或已执行的其他动作。

子智能体属于原始对话，不会作为独立话题出现，也不会出现在普通对话搜索中。删除原对话会停止其子智能体并删除保存的任务历史；对话分支不会复制子智能体。

网关重启后，已保存的任务历史和结果仍然可用。未完成任务会标为中断，并在可用时保留部分结果。nanobot 不会自动恢复这些任务，也不会重新发送完成通知；需要继续时，请要求它创建新任务。

进度和详情见 [WebUI 委派任务](../getting-started/webui.md#delegated-work)。WebUI 临时聊天不支持子智能体。SDK 使用 `ephemeral=True` 时，会等待委派结果，但不保存临时对话或其子智能体历史。

## 后台任务

`nanobot gateway` 启动后，会运行所属工作区的自动化任务，并注册系统任务：

- `agents.defaults.dream.enabled` 为 true 时注册 `dream`。
- `gateway.heartbeat.enabled` 为 true 时注册 `heartbeat`。

心跳读取 `<workspace>/HEARTBEAT.md`。如果 `## Active Tasks` 下有任务，nanobot 会执行，并只将有用或需要行动的结果发送到最近活跃的聊天目标。普通的“没有变化”结果不会发出。

用户创建的提醒使用同一 cron 服务，但不是受保护的心跳系统任务。它们在来源聊天或会话中作为定时轮次运行，通常把结果送回该渠道。

本地触发器也绑定会话，但没有自己的时间计划。在目标聊天中通过 `/trigger <name>` 创建后，本地脚本或外部服务可以运行 `nanobot trigger <id> "<message>"`，让 nanobot 在该会话中响应。webhook 服务、第三方认证和事件到消息的转换，由 nanobot 外部负责。触发消息保存在工作区，直到关联轮次成功完成。目标会话忙碌时，它会等待空闲，不会插入当前轮次。消息作为自动化轮次记录在会话中。投递语义是“至少一次”，外部系统应能处理重复消息；如果消息到达智能体后轮次失败，则标记失败，不会无限重试。

## 下一步

| 需求 | 文档 |
| --- | --- |
| 完成首次安装 | [快速开始](../getting-started/quick-start.md) |
| 配置服务商与模型 | [服务商与模型](providers-and-models.md) |
| 设置聊天应用 | [聊天应用](../getting-started/chat-apps.md) |
| 查看完整配置 | [配置参考](configuration.md) |
| 排查运行问题 | [故障排查](../advanced/troubleshooting.md) |
