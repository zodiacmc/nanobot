# 聊天命令

要在终端运行 `nanobot webui`、`nanobot status` 等命令？请查看 [CLI 参考](cli-reference.md)。

下面这些命令可以直接在聊天渠道和交互式 Agent 会话中发送：

| 命令 | 作用 |
| --- | --- |
| `/new` | 停止当前任务并开始新对话 |
| `/compact` | 压缩当前对话上下文，保留已保存的聊天历史 |
| `/stop` | 停止当前任务 |
| `/restart` | 重启 Bot |
| `/status` | 显示 Bot 状态 |
| `/model` | 显示当前模型和可用的模型 Preset |
| `/model <preset>` | 切换并保存当前 Session 的模型 Preset |
| `/dream` | 立即运行 Dream 记忆整理 |
| `/dream-log` | 显示最近一次 Dream 记忆变化 |
| `/dream-log <sha>` | 显示指定 Dream 记忆变化 |
| `/dream-restore` | 列出最近的 Dream 记忆版本 |
| `/dream-restore <sha>` | 把记忆恢复到某次变化之前 |
| `/dream-prompt` | 显示当前如何指导 Dream 整理记忆 |
| `/dream-prompt init` | 在 `prompts/dream.md` 创建可编辑的 Dream 记忆指南 |
| `/skill` | 列出已启用 Skill 及其说明 |
| `/trigger` | 显示本地 Trigger 用法 |
| `/trigger <name>` | 为当前聊天/会话创建有名称的本地 Trigger |
| `/pairing` | 列出待处理配对请求 |
| `/pairing approve <code>` | 批准配对码 |
| `/pairing deny <code>` | 拒绝待处理配对请求 |
| `/pairing revoke <user_id>` | 撤销当前渠道中以前批准的用户 |
| `/pairing revoke <channel> <user_id>` | 撤销指定渠道中以前批准的用户 |
| `/help` | 显示所有可用聊天命令 |

## 命令与文件路径

只有消息的第一个词与已注册的命令名称匹配时，网关才将它作为命令处理。名称不区分大小写，后面的参数必须符合该命令支持的格式。

其他文字会原样交给智能体，包括 `/tmp`、`/home/user/project` 和 `/Users/alice/report.md` 等路径。拼错的命令（例如 `/neaw`）也会作为普通消息处理，不再返回拼写建议。可以通过 `/help` 或命令菜单查看可用命令。

WebUI 正在生成回复时，按 Enter 发送的普通文字和文件路径会进入待发送队列。已注册的命令仍会立即送到网关。如果暂时无法获取命令列表，以斜杠开头的输入也会立即送达，避免 `/stop` 等控制命令排在任务后面。

路径也可能与命令重名：例如 `/new` 会开始新对话。要讨论这个目录，可以写 `/new/` 或“查看 /new 目录”。消息到达网关之前，聊天平台本身也可能先应用自己的命令规则。

## 配对

不在 Allowlist 中的人给 Bot 发私信时——无论是新用户，还是已有用户第一次使用新渠道——nanobot 都会自动返回一个 10 分钟后过期的**配对码**，例如 `ABCD-EFGH`。要授予访问权限，请执行：

```text
/pairing approve ABCD-EFGH
```

用 `/pairing` 查看谁正在等待。之后需要移除某人时，执行 `/pairing revoke <user_id>`；User ID 可以从 `/pairing list` 的输出中找到。

完整设置请看[配置参考：配对](configuration.md#pairing)。

## 模型 Preset

发送 `/model` 查看当前运行时模型：

```text
/model
```

回复会显示当前对话使用的模型，以及可以切换到的模型预设名称。`default` 也可选，代表实例的默认模型设置。

为后续对话切换 Preset：

```text
/model fast
/model deep
/model default
```

切换后的模型用于当前对话的后续回复，重启后仍会保留选择。它不会改变其他对话，也不会中断正在生成的回复。添加或配置可选模型的方法见[配置参考：模型预设](configuration.md#model-presets)。

## 目标

`/stop` 会停止当前工作，但不取消已保存的目标。取消进行中或受阻的目标，请使用 `/cancel_goal`，或在 WebUI 展开目标并选**取消目标**。取消进行中的目标也会停掉对应工作；取消受阻目标不影响其他回复。聊天历史保留。

## 本地 Trigger

如果本地脚本或其它服务以后需要向当前聊天/会话发送消息，使用 `/trigger <name>` 创建 Trigger。名称不能为空；只发送 `/trigger` 只会显示用法提示。

请从未来应当接收消息的聊天中创建：

```text
/trigger PR review
```

nanobot 会回复 Trigger ID，以及形如下面的命令：

```bash
nanobot trigger trg_8K4P2Q9X "Review PR #4502"
```

把 `"Review PR #4502"` 换成希望 nanobot 收到的消息。Trigger 会绑定创建它的会话，因此消息仍回到同一个聊天。保持 `nanobot gateway` 运行，才能投递 Trigger 消息。它会以自动化轮次启动并记录在该会话中，不会被当作普通用户消息。如果该会话正在执行另一轮，Trigger 会等到空闲，不会插入当前轮次。

Trigger Delivery 会保存在工作区，直到关联的 Agent 轮次成功完成。如果网关已经领取 Delivery，但在轮次结束前退出，下次启动会重新入队。这是一个 At-least-once 本地队列：进程在特定时机退出时，同一 Delivery 可能执行多次，因此外部脚本必须能安全处理重复消息。如果 Delivery 已经到达 Agent，但 Agent 轮次失败，它会在 Automations 中标记失败，不会无限重试。

内容较长或由脚本生成时，可以省略消息参数，通过 Stdin 传入：

```bash
printf '%s\n' "Review the latest failed CI job" | nanobot trigger trg_8K4P2Q9X
```

如果外部 Webhook 需要唤醒 nanobot，请自己运行一个小型 Webhook Service，由它在组装好最终消息后调用 Trigger 命令：

```bash
nanobot trigger <trigger-id> "<message>"
```

运行多个 nanobot 实例时，传入与网关相同的配置或工作区选择参数：

```bash
nanobot trigger --config ./bot-a/config.json trg_8K4P2Q9X "Nightly report"
nanobot trigger --workspace ./bot-a/workspace trg_8K4P2Q9X "Nightly report"
```

可以在 WebUI Automations 页面搜索、暂停/恢复、重命名、删除 Trigger，并复制它的命令。一个会话可以有多个 Trigger，就像可以有多个定时自动化任务一样。

本地 Trigger 与定时自动化、Heartbeat 和网关投递之间的关系，请看[自动化](automations.md)。

## 周期任务

周期后台检查由工作区中的 `HEARTBEAT.md`（默认 `~/.nanobot/workspace/HEARTBEAT.md`）驱动。`nanobot gateway` 启动时默认注册一个受保护的 Heartbeat Cron Job。它每 30 分钟检查一次文件；如果 `## Active Tasks` 下有任务，Agent 就执行它们，并且只把通过通知门槛的结果发送到最近活跃的聊天渠道。如果没有活动任务，或结果只是例行检查且没有有用变化，Heartbeat 会静默跳过。

Heartbeat 适合通常应保持安静的周期检查。用户创建的 Cron Job 不同：它们会在创建时所在的聊天/会话中作为定时轮次运行，并通常把结果送回该渠道。

\*\*设置方法：\*\*编辑 `~/.nanobot/workspace/HEARTBEAT.md`（`nanobot onboard` 会自动创建）：

```markdown
## Active Tasks

- Check weather forecast and notify me only if storms are expected
- Scan inbox for urgent emails and notify me if any are found
```

Agent 也可以替你管理这个文件。告诉它“添加一项周期后台检查”或“定期检查，但只有发生变化时才通知我”，它会更新 `HEARTBEAT.md`。已完成的任务应当从文件中删除，不要移动到其它章节。

可以在 `~/.nanobot/config.json` 修改间隔或关闭内置 Heartbeat：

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

Heartbeat Job 会以 `heartbeat` 名称出现在 `cron(action="list")` 中，但它由系统管理，不能用 `cron` 工具删除。要停止它，请把 `gateway.heartbeat.enabled` 设为 `false`，然后重启网关。

> \*\*注意：\*\*网关必须保持运行（`nanobot gateway`），而且你至少要与 Bot 聊过一次，让它知道应当把结果送到哪个渠道。
