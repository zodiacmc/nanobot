# 在 nanobot 中使用 AI Agent 记忆

本指南介绍 nanobot 的长期记忆：会话历史、压缩归档、持久记忆文件、Dream 整理，以及由 Git 记录的记忆变化。

## 完成后你会得到什么

- 持续保存会话历史的工作区
- 存放较早对话的压缩归档
- `USER.md`、`MEMORY.md` 等长期记忆文件
- 使用 Dream 筛选和整理长期记忆的流程

## 适用场景

当 Agent 需要跨会话记住稳定的偏好、项目事实、决策和反复使用的背景时，使用记忆功能。不要把所有原始聊天记录都塞入长期记忆；nanobot 会区分短期消息和经过整理、值得长期保留的知识。

## 开始之前

需要一个已配置模型、能够正常回复的 nanobot 实例。第一次使用时先完成[快速开始](../getting-started/quick-start.md)，再回到这里。已经在 WebUI 聊天的用户可以直接使用当前实例。

## 最小可用示例

在已有对话中表达一项明确的偏好，例如“Acme 的发布说明请使用简洁的要点列表”。然后逐条发送下面的命令，每一步完成后再继续：

```text
/compact
/dream
/dream-log
```

压缩会将近期对话写入 Dream 可以读取的归档。Dream 再判断哪些内容值得保存；请检查它的改动，确认偏好已进入 `USER.md` 或 `memory/MEMORY.md`。让 Agent 读取已保存的偏好，再在新对话中检查。纠正与恢复的方法见[保存并检查一项偏好](../use-nanobot/memory.md#save-and-check-a-preference)。

Dream 把核心偏好和事实保存在 `SOUL.md`、`USER.md` 和 `memory/MEMORY.md`。细节可存为 `memory/wiki/` 中相互链接的 Markdown 页面，需要时才读取，不会每轮都加载。旧工作区没有 Wiki 也不用迁移，Dream 会按需创建。

文件位于配置中的 Agent 工作区，默认通常为 `~/.nanobot/workspace/`。选择项目或新建话题不会移动或隔离这些记忆。

## 长期使用建议

- 项目或客户需要独立记忆时，配置不同实例。
- 长期事实保持简洁，旧对话细节留在 `history.jsonl` 中。
- 工作区需要自定义记忆规则时，运行 `/dream-prompt init`。
- 记忆会影响重要流程时，检查 Git 记录的改动。

## 安全提醒

- 记忆文件可能包含用户或项目的敏感事实。
- 分享工作区前，检查 `SOUL.md`、`USER.md` 和 `memory/MEMORY.md`。
- 个人和团队上下文使用不同工作区。

## 排查问题

- 最近的偏好没有保存：运行 `/compact`，等待完成，再运行 `/dream` 并检查 `/dream-log`。
- 记忆被错误修改：使用 `/dream-restore` 查看并恢复以前的版本。
- 新会话缺少背景：确认事实确已保存，且新会话使用同一个配置中的 Agent 工作区。

## 继续阅读

- [记忆](../use-nanobot/memory.md)
- [核心概念](../use-nanobot/concepts.md)
- [自动压缩配置](../use-nanobot/configuration.md#auto-compact)
- [聊天命令](../use-nanobot/cli-commands.md)
