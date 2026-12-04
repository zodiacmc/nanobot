# 如何改善 nanobot 中 Ollama 工具调用的 Prompt Cache 复用

当提示词的开头保持不变时，Ollama 可以复用之前的计算结果。部分模型模板会随着用户、助手和工具消息的变化，移动或移除工具定义，导致 Ollama 重新处理大段提示词。在较慢的本地硬件上，这可能让一次工具调用多花数十秒。

本指南帮助你诊断这一特定现象，并基于 `llama3.1:8b` 创建使用稳定前缀工具模板的派生标签。它不会修改 nanobot，也不会覆盖原始 Ollama 模型。

## 你将完成什么

- 一项可重复的双 Turn Cache 检查
- 一个可选的 `llama3.1:8b-prefix-stable-v1` Ollama 标签
- 一个使用该派生标签的 nanobot Model Preset

## 何时使用本指南

只有同时满足以下情况时才使用：

- 直接调用 Ollama 的响应速度正常；
- 模型调用工具后，nanobot 明显变慢；
- Ollama 日志先出现很长的主 Prompt、较短的工具跟进 Prompt，下一次主 Prompt 的初始 Cache 复用率又很低；
- 模型是 `llama3.1:8b`，且模板只会在最后一条用户消息中渲染具体工具。

不要在未检查工具调用格式的情况下，把该模板直接用于其他模型家族。

## 诊断渲染后的 Prompt

先停止已有 Ollama 进程，再启动一个单 Slot 的调试服务。单 Slot 更容易观察 Cache 序列。

**macOS 或 Linux**

```bash
OLLAMA_CONTEXT_LENGTH=16384 \
OLLAMA_NUM_PARALLEL=1 \
OLLAMA_DEBUG=1 \
ollama serve
```

**Windows PowerShell**

```powershell
$env:OLLAMA_CONTEXT_LENGTH = "16384"
$env:OLLAMA_NUM_PARALLEL = "1"
$env:OLLAMA_DEBUG = "1"
ollama serve
```

在另一个终端中使用全新 Session，并明确要求调用工具，让两个 Turn 都经过 Agent Loop：

```bash
nanobot agent --session cli:ollama-cache-check \
  --message "Use the exec tool to calculate 2+2, then answer"
nanobot agent --session cli:ollama-cache-check \
  --message "Use the exec tool to calculate 4+7, then answer"
```

在 Ollama 输出中，找到每一条 `new prompt` 及其后的第一条 `cached n_tokens`。后续逐渐增大的 `cached n_tokens` 是提示词评估进度，不是额外的初始缓存命中。

不利于 Cache 的工具模板可能出现如下模式：

```text
turn 1 main:             2 / 8460 initially cached
turn 1 tool follow-up: 3713 / 3758 initially cached
turn 2 main:          3767 / 8519 initially cached
```

Cache 本身仍在工作，但下一次主请求只能复用较短 Prompt 的前缀。剩余评估要花多久取决于硬件吞吐量。

如需同时检查 API 请求体，请在启动 Ollama 前设置 `OLLAMA_DEBUG_LOG_REQUESTS=1`。日志可能包含系统提示词、工作区上下文和用户消息。请只在本地保存，并在诊断后关闭请求日志。

## 为什么原始模板会出现该问题

测试所用的 `llama3.1:8b` 模板会有条件地在用户消息中展开工具定义：

```gotemplate
{{- if and $.Tools $last }}
  ... render tool definitions ...
{{- end }}
```

第一次请求以用户消息结尾，因此工具定义会在那里渲染。nanobot 追加助手工具调用及其结果后，原来的用户消息不再是最后一条，同一段 API 历史在渲染时便不再包含具体工具块。到下一条用户消息时，工具又出现在新位置。

这是模型模板行为。在 API 边界上，nanobot 仍然按顺序追加助手工具调用和工具结果，并发送相同的工具定义。

## 创建前缀稳定的派生模型

创建 `PrefixStable.Modelfile` 并写入以下内容。该模板把具体工具定义放在系统提示词中，使它们在用户消息和工具消息之间保持相同位置。

```dockerfile
FROM llama3.1:8b

TEMPLATE """{{- if or .System .Tools }}<|start_header_id|>system<|end_header_id|>
{{- if .System }}

{{ .System }}
{{- end }}
{{- if .Tools }}

Cutting Knowledge Date: December 2023

When you receive a tool call response, use the output to format an answer to the original user question.

You are a helpful assistant with tool calling capabilities.

Given the following functions, respond with a JSON function call with the proper arguments when a tool is needed.

Respond in the format {"name": function name, "parameters": dictionary of argument name and its value}. Do not use variables.

{{ range .Tools }}
{{- . }}
{{ end }}
{{- end }}<|eot_id|>
{{- end }}
{{- range $i, $_ := .Messages }}
{{- $last := eq (len (slice $.Messages $i)) 1 }}
{{- if eq .Role "user" }}<|start_header_id|>user<|end_header_id|>

{{ .Content }}<|eot_id|>{{ if $last }}<|start_header_id|>assistant<|end_header_id|>

{{ end }}
{{- else if eq .Role "assistant" }}<|start_header_id|>assistant<|end_header_id|>
{{- if .ToolCalls }}
{{ range .ToolCalls }}
{"name": "{{ .Function.Name }}", "parameters": {{ .Function.Arguments }}}{{ end }}
{{- else }}

{{ .Content }}
{{- end }}{{ if not $last }}<|eot_id|>{{ end }}
{{- else if eq .Role "tool" }}<|start_header_id|>ipython<|end_header_id|>

{{ .Content }}<|eot_id|>{{ if $last }}<|start_header_id|>assistant<|end_header_id|>

{{ end }}
{{- end }}
{{- end }}"""
```

创建新标签：

```bash
ollama create llama3.1:8b-prefix-stable-v1 -f PrefixStable.Modelfile
ollama list
```

Ollama 会复用现有模型 Layer。新标签只增加较小的模板和 Manifest，不会复制基础权重。

## 在 nanobot 中选择派生模型

打开**设置 → 模型 → 新建预设**，选择 Ollama 连接，填写派生模型名称并保存。如果预设未启用，先选择**启用预设**，再拖动到已启用预设的第一位，标记为**主要**。它会成为没有独立模型选择的会话的默认模型，包括下面新建的 CLI 会话。

CLI 必须使用与 WebUI 相同的 nanobot 主目录。如果 WebUI 使用自定义目录，在每个子命令前加上 `--home <path>`。

手动配置

把以下预设合并到该实例的 `config.json`，将它设为默认模型：

```json
{
  "providers": {
    "ollama": {
      "apiBase": "http://localhost:11434/v1"
    }
  },
  "modelPresets": {
    "Ollama Llama 3.1 prefix-stable": {
      "provider": "ollama",
      "model": "llama3.1:8b-prefix-stable-v1",
      "maxTokens": 2048,
      "contextWindowTokens": 16384,
      "temperature": 0.1
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "Ollama Llama 3.1 prefix-stable"
    }
  }
}
```

运行 `nanobot status`，确认 **Model** 显示 `llama3.1:8b-prefix-stable-v1`，再重复双轮检查。如果 `cli:ollama-stable-check` 已存在并保存了自己的模型选择，请为下面两次调用换用同一个全新会话名称。

```bash
nanobot status
nanobot agent --session cli:ollama-stable-check \
  --message "Use the exec tool to calculate 2+2, then answer"
nanobot agent --session cli:ollama-stable-check \
  --message "Use the exec tool to calculate 4+7, then answer"
```

在一次使用 Ollama 0.32.1、`llama3.1:8b` 和单个槽位的受控测试中，第二次主请求的初始缓存命中从 `3767 / 8519`（44.22%）提升到 `8505 / 8520`（99.82%），需重新评估的 Token 从 4752 降至 15。这只是诊断示例，不是性能保证。

## 回滚

在**设置 → 模型**中，将原预设移回已启用预设的第一位，并停用派生预设。对于保存过独立模型选择的对话，还需要在输入框的模型菜单中选回原预设。

手动配置

将实例 `config.json` 中的 `agents.defaults.modelPreset` 改回原预设。

确认配置和会话都不再使用派生标签后，再将它删除：

```bash
ollama rm llama3.1:8b-prefix-stable-v1
```

删除派生标签不会删除 `llama3.1:8b`。

## 限制

- 以上模板只适用于测试过的 `llama3.1:8b` 工具调用格式。
- Ollama 或模型发布方可能在后续版本中更新原始模板。
- 用于无人值守任务前，请验证多次工具调用、工具错误、并行调用和长对话。
- 更高的 Cache 复用率能减少 Prompt 评估，但模型生成、工具执行、进程启动和存储仍可能是主要耗时。
- 多个 Ollama Slot 会改变 Cache 调度，结果可能不同。

## 相关 nanobot 文档

- [Provider Cookbook：Ollama 本地模型](../use-nanobot/provider-cookbook.md#recipe-ollama-local-model)
- [Provider 与模型：Ollama](../use-nanobot/providers-and-models.md#ollama)
- [故障排查](../advanced/troubleshooting.md)
