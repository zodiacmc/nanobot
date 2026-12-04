# 运行长期任务

nanobot 支持持续目标、持久会话、定时自动化和本地触发器，适用于需要不止一次回答的工作。

## 完成后你会得到什么

- 一个可正常工作的本地 Agent
- 保留上下文的聊天会话
- 持续目标或自动化任务
- 用于后台运行与投递的 Gateway

## 适用场景

任务不是一次回答就能结束时，可以使用这条路径，例如项目工作、定期检查、定时摘要、文件维护、多步研究，以及脚本或构建任务触发的工作。

## 开始之前

需要一个已经配置模型并能正常回复的实例。第一次设置时先完成[快速开始](../getting-started/quick-start.md)，再回到这里。已有 WebUI 用户可以继续使用当前实例。

## 最小可用示例

正在运行的 WebUI 或 TUI 已经连接 Gateway。在当前聊天中启动一个持续目标：

```text
/goal Review this workspace, identify missing tests, and propose the smallest next fix.
```

定时或触发式任务应从目标聊天中创建，以便 nanobot 关联正确的会话和项目上下文。

希望关闭交互式启动器后仍然继续运行时，在终端将已有 Gateway 转为后台运行：

```bash
nanobot gateway --background
nanobot gateway status
```

使用与该实例一致的 `--config` 和显式 `--workspace` 参数。在 TUI 中，`/detach` 也能关闭客户端并保留 Gateway。后台 Gateway 本身不能在机器关机后继续运行；系统服务设置见[部署](../advanced/deployment.md)。依赖定时任务前，请先了解[重启后的调度与投递行为](../use-nanobot/automations.md#delivery-and-reliability)。

## 长期使用建议

活跃目标可以超过普通迭代次数上限，并消耗更多模型 token。请给出明确且有界的完成标准。`/stop` 中断正在执行的工作，但不取消已保存的目标；取消也不会撤销已执行的操作。

`/stop` 会停止当前工作，但不取消已保存的目标。取消进行中或受阻的目标，请使用 `/cancel_goal`，或在 WebUI 展开目标并选**取消目标**。取消进行中的目标也会停掉对应工作；取消受阻目标不影响其他回复。聊天历史保留。

- 聊天渠道、WebUI、自动化和本地触发器都需要 Gateway 持续运行。
- 需要保留上下文的工作，使用稳定的 Session Key 或聊天会话。
- 明确限定目标范围，并写清完成条件。
- 正式依赖时间安排前，在 WebUI 的 Automations 中检查任务。

## 安全提醒

- 持续目标是真正拥有工具访问权限的委托任务。
- 安排无人值守工作前，先限制工作区和 Shell 执行。
- 收紧聊天访问，避免陌生用户创建目标或自动化。

## 排查问题

- 目标似乎停滞：检查活动会话与 Gateway 日志。
- 自动化没有运行：确认它已关联聊天或会话，且 Gateway 仍在线。
- 本地触发失败：检查是否使用了 WebUI Automations 页面复制的命令。

## 继续阅读

- [自动化](../use-nanobot/automations.md)
- [WebUI 自动化](../getting-started/webui.md#automations)
- [聊天命令](../use-nanobot/cli-commands.md)
- [记忆](../use-nanobot/memory.md)
- [部署](../advanced/deployment.md)
