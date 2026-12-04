# 记忆

nanobot 将近期聊天与偏好等长期信息分开保存。对话变长或手动运行 `/compact` 时，会生成摘要；启用 Dream 后，它可以按计划或在你运行 `/dream` 时，根据摘要更新长期记忆。你可以检查和纠正保存的偏好。Agent 回复“明白了”本身不代表偏好已经写入持久文件。

Dream 把核心偏好和事实保存在 `SOUL.md`、`USER.md` 和 `memory/MEMORY.md`。细节可存为 `memory/wiki/` 中相互链接的 Markdown 页面，需要时才读取，不会每轮都加载。旧工作区没有 Wiki 也不用迁移，Dream 会按需创建。

## 记忆分层

nanobot 不使用一个巨大的文件保存所有记忆，而是分为不同层次：

- `session.messages` 保存当前短期对话。
- `memory/history.jsonl` 保存压缩后的历史摘要。
- `SOUL.md`、`USER.md` 和 `memory/MEMORY.md` 保存持久知识。
- `GitStore` 记录持久文件随时间发生的变化。

这样可以减轻当前对话负担，同时保留经过整理的长期背景。

## 处理流程

长期记忆分两步更新。

### 第一步：压缩归档

对话变长时，nanobot 总结本次压缩覆盖的内容，并将结果追加到 `memory/history.jsonl`。模型继续使用摘要及摘要之后的消息。原始消息仍保留在已保存的聊天记录中，但被摘要覆盖的内容不再逐字发送给模型。摘要会保留有用的长期事实，以及继续当前工作需要的简短交接信息。

配置的空闲时长到期，或发送 `/compact` 时，也会执行压缩。空闲时间与关闭自动空闲压缩的方法见[自动压缩](configuration.md#auto-compact)。

内置聊天渠道默认不发送自动压缩的开始、结束通知。这只影响聊天提示，不会关闭压缩；WebUI/TUI 仍保留结构化状态和历史。手动 `/compact` 继续显示开始与结果反馈。可以全局设置 `channels.showCompactionNotices: true`，也可以在单个渠道设置 `showCompactionNotices` 覆盖默认值。省略或设为 `null` 时继承全局设置；已有明确的 QQ 覆盖值会保留。

历史摘要每行一个 JSON 记录，方便跟踪 Dream 已处理的位置。它主要是内部工作历史，不是永久归档：

```json
{"cursor": 42, "timestamp": "2026-04-03 00:02", "content": "- User prefers dark mode\n- Decided to use PostgreSQL"}
```

计划或手动 Dream 运行后，nanobot 可以清理最早且已处理的条目，并原子重写文件。默认保留目标为 1000 条；尚未被 Dream 处理的条目即使超出目标也会保留。因此，这份日志不永久保留每次摘要，它是整理最终记忆的材料。

### 第二步：Dream

Dream 负责进一步整理。启用 Dream 且 Gateway 正在运行时，它按计划执行，也可以手动触发。独立的 Python SDK 实例不会启动这个调度器。

Dream 读取：

- `memory/history.jsonl` 中的新条目
- 当前 `SOUL.md`
- 当前 `USER.md`
- 当前 `memory/MEMORY.md`

然后在一轮处理中对长期文件作必要的小范围修改，而不是把所有内容全部重写。它会判断哪些信息值得保存，不是简单复制归档。

## 文件位置

本页的 `workspace` 指配置中的 **Agent 工作区**，默认是 `~/.nanobot/workspace/`，也可以通过 `--workspace` 指定。在 WebUI 选择另一个项目只会改变该聊天的项目上下文和工具工作目录，不会移动下面的文件。

```text
workspace/
├── .git/                # 长期记忆文件的版本历史
├── SOUL.md              # 长期表达方式与沟通风格
├── USER.md              # 用户的稳定信息
├── prompts/
│   ├── README.md        # 记忆规则文件说明
│   └── dream.md         # 可选的 Dream 整理规则
└── memory/
    ├── MEMORY.md        # 项目事实、决策与持久背景
    ├── history.jsonl    # Dream 后按保留策略清理的摘要
    ├── .cursor          # 摘要写入游标
    └── .dream_cursor    # Dream 处理游标
```

所选项目可以提供自己的 `AGENTS.md`，但项目中的 `SOUL.md`、`USER.md` 和 `memory/` 不会替代 Agent 的上述文件。这样同一个 Agent 跨项目工作时能保持身份和记忆连续。身份或记忆需要隔离时，使用[独立配置的 Agent 工作区](../advanced/multiple-instances.md)。新聊天、SDK `session_key` 或项目切换都不会创建独立的长期记忆。

这些文件各有职责：`SOUL.md` 记录表达方式，`USER.md` 记录用户与偏好，`MEMORY.md` 记录工作中持续有效的事实，`history.jsonl` 则记录整理过程中的历史摘要。

## 为什么使用 history.jsonl

旧的 `HISTORY.md` 便于阅读，但不适合稳定的增量处理。`history.jsonl` 提供稳定游标、机器解析、批处理和迁移能力，也便于区分原始历史与整理后的知识。

仍可以用常见工具搜索它：

```bash
# grep
grep -i "keyword" memory/history.jsonl

# jq
cat memory/history.jsonl | jq -r 'select(.content | test("keyword"; "i")) | .content' | tail -20

# Python: last 20 matching entries
python - <<'PY'
import json
from collections import deque

matches = deque(maxlen=20)
with open('memory/history.jsonl', encoding='utf-8') as history:
    for line in history:
        if line.strip():
            content = json.loads(line).get('content', '')
            if 'keyword' in content.lower():
                matches.append(content)
print('\n'.join(matches))
PY
```

`history.jsonl` 用于结构化处理，`SOUL.md`、`USER.md` 和 `MEMORY.md` 则承载整理后的知识。

## 命令

| 命令 | 作用 |
| --- | --- |
| `/compact` | 总结当前上下文，同时保留已保存的聊天历史 |
| `/dream` | 立即运行 Dream |
| `/dream-log` | 查看最近的 Dream 记忆改动 |
| `/dream-log <sha>` | 查看指定改动 |
| `/dream-restore` | 列出最近的记忆版本 |
| `/dream-restore <sha>` | 恢复到指定改动之前的记忆状态 |
| `/dream-prompt` | 查看 Dream 的记忆整理规则 |
| `/dream-prompt init` | 在 `prompts/dream.md` 创建可编辑规则 |

自动记忆并不意味着不可见；你始终可以检查、理解和恢复改动。

## 保存并检查一项偏好

在已有 WebUI 或 TUI 聊天中表达一项具体偏好，例如：

```text
Acme 的发布说明请使用简洁的要点列表，并采用英式拼写。
```

需要立即整理时，先发送 `/compact` 并等待完成，再发送 `/dream` 并等到完成消息。Dream 读取的是压缩历史，短对话之后直接运行而没有先压缩，可能找不到新材料；模型也可能判断不需要新增持久记忆。

用 `/dream-log` 查看改动。通过本地编辑器检查 Agent 工作区中的 `USER.md` 和 `memory/MEMORY.md`，或先选择该工作区，再让 Agent 读取。在其他项目使用 **Default Permission** 的聊天可能无权直接读取这些文件。口头确认并不证明文件发生了变化；在同一实例新建聊天，询问已保存的发布说明风格，检查能否复用。

需要纠正时，明确说明新值应替换什么，再重复压缩、Dream 和检查。也可以直接编辑持久文件，但应留意未处理历史中是否仍有冲突的旧指令。`/dream-restore` 列出版本，`/dream-restore <sha>` 恢复到该次改动之前，连同该版本中的其他改动一起回退。

Dream 会整理本次启动时所有待处理摘要，只有整轮成功才会推进进度。失败会在下次重试同一范围，不会自动撤销已写入的内容。先看 `/dream-log` 再执行 `/dream-restore <sha>`：恢复会同时处理受管理的记忆文件和 Wiki，不能只恢复一页。先保存或提交手工改动。

不同客户的私有上下文应使用不同[实例](../advanced/multiple-instances.md)。给事实标注客户名有助于整理，但不隔离访问权限。

## 记忆版本

Dream 修改长期文件后，nanobot 可以通过 `GitStore` 记录变化。你可以检查差异、比较版本并恢复之前的状态，让记忆变更可追溯。

## 指导 Dream

Dream 默认按内置规则判断保留、更新或删除哪些信息，多数用户无需调整。

某个工作区需要不同整理方式时，创建可编辑规则：

```text
/dream-prompt init
```

文件位于：

```text
workspace/prompts/dream.md
```

使用 Markdown 编辑即可。文件非空时，Dream 会先使用它指导当前工作区的整理，再读取最新历史。无需把历史粘贴进规则文件，Dream 会自动添加当前的 `## Conversation History` 块。

删除 `prompts/dream.md` 或将其留空，可恢复默认行为。每个工作区拥有独立规则，不影响其他 nanobot 工作区。

## 配置

在 **Settings → Capabilities → Memory consolidation** 启用或关闭 Dream。频率、Cron 覆盖与模型覆盖没有图形控件，需要直接配置。

Dream 位于 `agents.defaults.dream`：

```json
{
  "agents": {
    "defaults": {
      "dream": {
        "intervalH": 2,
        "modelOverride": null
      }
    }
  }
}
```

| 字段 | 含义 |
| --- | --- |
| `intervalH` | 运行间隔，单位为小时 |
| `cron` | 优先于 `intervalH` 的 Cron 表达式 |
| `modelOverride` | 可选的 Dream 模型预设名称 |

`intervalH` 是常规频率设置，内部按 `every` 调度。设置 `cron` 后会覆盖间隔，可使用 `0 */4 * * *` 等表达式。`modelOverride` 只接受 `model_presets` 中的命名预设，不接受原始模型 ID；省略时使用主 Agent 选择的运行时。

## 日常使用

对话不必携带无限历史，长期事实可以经过整理而保持清楚；必要时，你可以检查并恢复记忆。关键不是保存每一句话，而是确认值得保留的内容确实进入了正确文件。
