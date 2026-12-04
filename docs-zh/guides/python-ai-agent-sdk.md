# 使用 Python SDK

本指南帮助你判断何时应使用 nanobot Python SDK，而不是直接调用模型。SDK 运行与 CLI 相同的 Agent 运行时，包括模型路由、工具、工作区访问、会话历史、记忆、流式事件和运行状态接口。

## 完成后你会得到什么

- 创建 `Nanobot` 的 Python 脚本
- 一次通过代码发起的 Agent 运行
- 可选的流式输出与工具活动展示

## 适用场景

Notebook、评测、产品后端、本地脚本和工作流需要直接操作 Agent 会话、记忆、Hook、运行状态或结构化结果时，使用 Python SDK。

如果调用方是另一种语言或独立进程，需要通过 HTTP 访问 nanobot，则使用 OpenAI 兼容 API。

## 开始之前

需要一个已经配置模型、能够正常回复的实例。首次使用先完成[快速开始](../getting-started/quick-start.md)。已经在 WebUI 工作时，可以继续使用当前实例的配置。

## 最小可用示例

```python
import asyncio

from nanobot import Nanobot

async def main() -> None:
    async with Nanobot.from_config() as bot:
        result = await bot.run("List the top-level files in this workspace.")
    print(result.content)

asyncio.run(main())
```

## 长期使用建议

- 相关工作复用同一个 `Nanobot` 实例。
- 任务或评测案例需要持久历史时，传入 `session_key`。不同 Key 仍共享工作区文件与长期记忆。
- 调用方需要实时文本、工具或失败事件时，使用 `bot.stream(...)`。
- 使用 Hook 记录审计日志或接入自定义可观测性系统。
- 短生命周期脚本请参阅[持久保存记忆](../advanced/python-sdk.md#persist-memory-in-a-short-lived-script)：关闭 SDK 不会自动运行 Dream。

## 安全提醒

- SDK 使用与 CLI 相同的配置、工作区、工具和密钥。
- 不要在广泛文件或 Shell 权限下执行不可信提示词。
- 不同产品或租户使用不同的配置与工作区路径。

## 排查问题

- SDK 失败时，先在同一环境中运行 `nanobot agent -m "Hello!"`。
- 打印 `bot.runtime.workspace` 和 `bot.runtime.model`，确认加载了预期配置。
- 从系统服务运行脚本时，显式指定 `config_path` 和 `workspace`。

## 继续阅读

- [Python SDK 完整参考](../advanced/python-sdk.md)
- [配置参考](../use-nanobot/configuration.md)
- [核心概念](../use-nanobot/concepts.md)
