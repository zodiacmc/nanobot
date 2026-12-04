# My Tool：运行时状态

这篇参考面向配置运行环境的维护者，说明智能体可以读取或修改什么，以及修改会保存到哪里。临时便笺在同一个运行时的多轮对话间保留，重启后丢失；使用该运行时的会话共享它，不能把它当作会话私有存储或长期偏好。

## 用途

文件、搜索等工具用于处理外部任务，`my` 则帮助智能体了解自己的运行环境：

- **查看当前状态**：当前模型、可访问的项目、每次运行的迭代上限。
- **调整运行参数**：允许写入时，调整后续运行的迭代上限，或选择当前会话下一轮使用的模型预设。
- **保存临时便笺**：跨轮次保存非敏感信息，但不依赖它在重启后保留。

## 配置

默认启用且只读，智能体只能检查，不能修改。

```yaml
tools:
  my:
    enable: true       # default: true
    allow_set: false   # default: false (read-only)
```

需要允许智能体调整参数或选择模型预设时，设置 `tools.my.allow_set: true`。

旧字段 `tools.myEnabled` / `tools.mySet` 会在加载时自动迁移，下次 `nanobot onboard` 刷新配置时写回文件。

大多数修改仅保存在内存中。例外是 `model_preset`：它保存到当前会话，重启后仍然保留。

## check：查看状态

不指定 `key` 时返回可检查的运行时设置概览。以下数值仅为示例：

```text
my(action="check")
# → max_iterations: 40
#   context_window_tokens: 200000
#   model: 'anthropic/claude-sonnet-4-6'
#   model_preset: 'deep'
#   workspace: PosixPath('/tmp/agent-workspace')
#   workspace_sandbox: {...}
#   provider_retry_mode: 'standard'
#   max_tool_result_chars: 16000
#   ...
```

指定 `key` 可读取某个字段：

```text
my(action="check", key="workspace_sandbox.workspace_root")
# → 当前项目路径

my(action="check", key="model")
# → 当前模型

my(action="check", key="web_config.enable")
# → 网页工具是否启用
```

### 常见检查

| 需要了解的信息 | 调用方式 |
| --- | --- |
| 当前模型 | `check("model")` |
| 当前模型预设 | `check("model_preset")` |
| 每次运行的迭代上限 | `check("max_iterations")` |
| 上下文窗口容量 | `check("context_window_tokens")`，不是当前占用或剩余容量 |
| 当前项目 | `check("workspace_sandbox.workspace_root")` |
| 文件访问是否限制在项目内 | `check("workspace_sandbox.restrict_to_workspace")` |
| 可检查的运行时设置 | `check()` |

`workspace` 只是旧式智能体工作区路径的显示值，不代表当前项目，也不授予访问权限。查看当前项目和文件限制请使用 `workspace_sandbox`。`exec_config` 单独显示命令执行沙箱设置；命令执行的目录绑定不会授予文件工具访问权限。

## set：调整运行参数

修改不要求重启。`model_preset` 保存到当前会话，在它的下一轮生效。其他可写参数更新到内存中；增加迭代上限不会延长已经开始执行的那一轮。

活动会话中禁止直接修改 `model` 和 `context_window_tokens`，因为它们改变的是共享实例默认值。需要切换模型或上下文窗口时，应选择已配置的具名预设。

```text
my(action="set", key="max_iterations", value=80)
# → 把后续运行的迭代上限从 40 提高到 80

my(action="set", key="model_preset", value="fast")
# → 为当前会话的下一轮选择已配置的 fast 预设
```

也可以保存非敏感的临时信息。同一运行时的会话共享这些值，它们会保留到运行时重启：

```text
my(action="set", key="task_focus", value="documentation")
my(action="set", key="response_style", value="concise")
my(action="set", key="task_complexity", value="high")
# → 跨轮次保留，但重启后丢失
```

### 参数校验

不符合类型或范围要求的值会被拒绝。

| 参数 | 类型 | 范围 | 作用 |
| --- | --- | --- | --- |
| `max_iterations` | int | 1–100 | 一次智能体运行中的模型与工具迭代上限 |
| `context_window_tokens` | int | 4,096–1,000,000 | 实例默认值；会话内通过预设选择 |
| `model` | str | 非空 | 实例默认值；会话内通过预设选择 |
| `model_preset` | str | 已配置的预设名称 | 当前会话下一轮使用的预设 |

`provider_retry_mode` 和 `max_tool_result_chars` 必须与现有值的类型一致。设置 `workspace` 只会改变旧式显示字符串，不会切换项目、命令执行目录或文件权限。未知的顶层字段会保存为可安全表示为 JSON 的便笺，不会创建新的运行时配置。`my` 不能修改嵌套配置字段。

## 使用示例

### 为复杂任务选择预设

```text
智能体：这个代码库较大，我会为会话下一轮选择已配置的 deep 预设。
→ my(action="set", key="model_preset", value="deep")
```

### 为简单任务选择预设

```text
智能体：接下来是简单问题，我会为下一轮选择 fast 预设。
→ my(action="set", key="model_preset", value="fast")
```

### 跨轮次保留临时偏好

```text
第 1 轮：my(action="set", key="user_prefers_concise", value=True)
第 2 轮：my(action="check", key="user_prefers_concise")
# → True；仅在该运行时存续期间保留
```

### 检查网页工具是否启用

```text
用户：你为什么没有搜索网页？
智能体：我先检查网页工具配置。
→ my(action="check", key="web_config.enable")
# → False
智能体：网页工具未启用，请在配置中设置 tools.web.enable: true。
```

### 查看上下文容量

```text
智能体：我先检查配置的上下文窗口容量。
→ my(action="check", key="context_window_tokens")
# → context_window_tokens: 200000
```

这是配置容量，不是当前占用、剩余空间或累计 Token 用量。`my` 不提供 `_last_usage`。查看上下文占用和每轮用量，请参阅 [WebUI 活动与上下文指示](../getting-started/webui.md#activity-and-context-usage)。

### 查看子智能体任务

请使用独立的 `subagent` 工具，而不是 `my`。列出当前会话的活动任务或查看已知任务 ID：

```text
subagent(action="check")
subagent(action="check", task_id="<task-id>")
```

只能访问当前会话拥有的任务。已完成任务会离开活动列表，但可以通过已知 ID 读取仍保留的结果。没有当前会话身份时，检查会失败。后台结果会自动送达，不需要反复轮询。

## 安全边界

**该工具不会重写 `config.json`。** 实例级修改仅保存在内存中，`model_preset` 只持久化为当前会话的模型选择。

### 不可访问的内容

以下内部对象不向该工具暴露，既不能查看，也不能修改：

| 类别 | 属性 | 原因 |
| --- | --- | --- |
| 核心设施 | `bus`、`provider`、`_running` | 不允许通过工具修改运行设施 |
| 工具注册表 | `tools` | 不允许智能体移除自己的工具 |
| 子系统 | `runner`、`sessions`、`consolidator`、`subagents` 等 | 应使用专用工具，不读取内部管理对象 |
| 敏感内部数据 | `_mcp_servers`、`_pending_queues` 等 | 可能涉及凭据或消息路由 |
| 安全边界 | `restrict_to_workspace`、`channels_config` | 不能通过运行时工具绕过限制 |
| Python 内部属性 | `__class__`、`__dict__` 等 | 不允许通过属性遍历访问内部对象 |

### 只读设置

| 类别 | 属性 | 范围 |
| --- | --- | --- |
| 工作区访问 | `workspace_sandbox` | 可查看当前项目及文件限制，不能改变权限 |
| 命令执行配置 | `exec_config` | 可查看是否启用及沙箱设置，不能修改 |
| 网页工具配置 | `web_config` | 可查看是否启用，不能修改 |

### 敏感字段保护

不论父路径是什么，名称匹配 `api_key`、`password`、`secret`、`token` 等敏感字段的子路径都会被拒绝，不能查看或设置。例如，不能通过 `web_config.search.api_key` 读取凭据。
