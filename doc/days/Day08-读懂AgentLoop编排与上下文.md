# Day08・读懂 AgentLoop 编排层与上下文拼装

> 阶段 2（精读
>
> 源码）。目标：先抛开 "模型为什么这么聪明"，看清一条消息从进来
>
> 到发出去，在框架里被哪些对象、哪些阶段接管；再看清发给模型的那份消息列表（system + 历史 + 当前消息）是怎么拼出来的。模型调工具再循环的内层细节归 Day9，今天不展开。
> 上级文档：
>
> [../MCP-Agent学习总览.md](../MCP-Agent学习总览.md)
>
>  第 4.3 节（源码地图与循环拆解）。

## 1. 今日目标与验收标准

**做完后你应该能：**



* 说出一条入站消息在框架里的编排链路：Channel → AgentLoop → ContextBuilder → AgentRunner → OutboundMessage；

* 在 `loop.py` 里定位一轮对话被拆成的七个阶段，并说清每个阶段的职责；

* 画出 `ContextBuilder` 拼 system prompt 和 transcript（消息列表）的结构；

* 说清 `TurnContext` 与 `TranscriptInput` 两个数据容器各自装什么；

* 明确哪些属于今天的编排 / 拼装层，哪些留到 Day9 的 Runner 内层循环。

**验收清单（逐条打勾）：**



* [ ] 能默画一条消息从入站到出站的对象流转图；

* [ ] 能在源码里指出七个阶段对应的方法与行号；

* [ ] 能说出 system prompt 由哪几块组成、分别来自工作区文件还是模板；

* [ ] 能说清 transcript 的三段结构：system、history、current；

* [ ] 知道 Runner 内层循环（模型 ↔ 工具反复往返）是 Day9 内容，今天不深入。

## 2. 今天精读哪两个文件



| 文件                         | 角色                             | 规模       |
| -------------------------- | ------------------------------ | -------- |
| `nanobot/agent/loop.py`    | 编排层：会话排队、阶段调度、一轮状态管理、落库与出站     | 约 2588 行 |
| `nanobot/agent/context.py` | 上下文拼装：system prompt、历史、当前消息的组装 | 约 400 行  |

今天**只看接口不展开** `nanobot/agent/runner.py`：它是真正执行 "模型请求 → 工具调用 → 结果回填" 内层循环的地方，Day9 再逐段拆。阅读方式是按下面给的行号跳读，不要逐行通读 `loop.py`。

## 3. 分层站位图

先建立全局位置感，再钻进源码：



```
Channel（cli / webui / feishu …）
        │  收一条消息，封装成 InboundMessage
        ▼
AgentLoop（loop.py，编排层）
        │  会话排队 → 建 TurnContext → 分七个阶段跑
        │  build 阶段调用 ContextBuilder 拼好 transcript
        ▼
ContextBuilder（context.py，上下文拼装）
        │  产出 messages = [system, ...history, current]
        ▼
AgentRunner（runner.py，内层循环，Day9）
        │  拿 transcript + 工具清单，反复请求模型并执行工具
        ▼
OutboundMessage  →  回到 Channel 发给用户
```

## 4. 编排主路径（`loop.py`）

### 4.1 入站分发：`_dispatch_inbound`（行 1353）

所有渠道的消息最终都汇到这里。它做的是 "路由判断"，不直接跑模型：



* 取会话键 `msg.session_key`；先处理会话丢弃等运行时控制消息（1356）；

* 优先级命令（如 `/help` 一类）走内联分发 `_dispatch_command_inline`，不进普通队列（1366）；

* 会话队列已存在时，按恢复准入规则判断是否接纳（1371）；

* 普通消息一律交给 `_enqueue_session_message` 入队（1384）。

### 4.2 会话队列：`_run_session_queue`（行 1456）→ `_dispatch_one`（行 1504）

每个会话有独立队列，消息在同一会话内**串行**处理，避免两轮并发互相覆盖历史。

`_dispatch_one` 在真正处理一条消息前做兜底准备：



* 取该会话的锁（`_get_session_lock`，1519）与并发门（1520）；

* 读会话头 `peek_header`（1512），校验会话代次 `session_generation` 是否仍匹配（1541）；

* 构造投递对象 `delivery`（1547），随后调 `_process_message`（1552）；

* 处理完调 `delivery.complete` 收尾并发布完成事件（1557）。

### 4.3 一轮的状态容器：`TurnContext`（行 146）

`TurnContext` 是 "这一轮对话" 的随身状态袋。`_process_message` 开头新建一个，后续所有阶段都往它上面读写关键字段：



| 字段（行号附近）                                         | 含义                          |
| ------------------------------------------------ | --------------------------- |
| `msg` / `session_key` / `turn_id`                | 入站消息、会话键、本轮唯一 ID            |
| `session` / `runtime`                            | 会话状态、本轮使用的模型运行时             |
| `history` / `transcript_input`                   | 历史消息、待拼装的原始输入               |
| `request_context` / `runtime_context_blocks`     | 请求级上下文、运行时上下文块              |
| `final_content` / `all_messages` / `stop_reason` | Runner 跑完后的最终文本、完整消息列表、终止原因 |
| `outbound` / `suppress_response`                 | 组装好的出站消息、是否抑制回复             |
| `tools` / `events` / `streaming`                 | 本轮工具注册表、事件出口、是否流式           |

两个取数方法值得注意：`require_runtime`（197）要求 BUILD 阶段先就绪；`require_session`（203）要求 RESTORE 阶段先就绪 —— 阶段顺序靠这种断言兜底。

### 4.4 七阶段：`_process_message`（行 1736，阶段序列在 1833–1841）

这是今天最核心的一张表。`_process_message` 建好 `TurnContext` 后，按固定顺序调用七个阶段，每个阶段由 `_run_turn_stage`（1845）统一包裹（计时、日志、异常归属）：



| 顺序 | 阶段名     | 方法                  | 行号   | 职责                               |
| -- | ------- | ------------------- | ---- | -------------------------------- |
| 1  | restore | `_restore_turn`     | 1949 | 规整附件引用、读取 / 恢复会话状态与历史            |
| 2  | compact | `_compact_session`  | 2007 | 检查是否需要上下文压缩（摘要 / 裁剪）             |
| 3  | command | `_dispatch_command` | 2017 | 内置命令短路；命中则直接回命令回复，**不进模型**       |
| 4  | build   | `_build_turn`       | 2076 | 解析模型运行时、取历史、构造 `TranscriptInput` |
| 5  | run     | `_run_turn`         | 2187 | 调 Runner 跑模型 / 工具内层循环（Day9 展开）   |
| 6  | save    | `_persist_turn`     | 2219 | 把本轮消息、状态、用量落库                    |
| 7  | respond | `_prepare_outbound` | 2268 | 组装出站消息；失败 / 抑制 / 后台结果分别处理        |

注意 command 阶段排在 build、run **之前**：这就是为什么 `/help` 这类命令不会先消耗一次模型请求。

### 4.5 build 阶段细节：`_build_turn`（行 2076）

这一阶段只做 "准备好给模型的原料"，不发起模型请求：



* 解析本轮 `runtime`（模型、预设、上下文窗口等，2079）；

* 取历史：`ctx.history = await self.runner.prepare_prompt(session.get_history, ...)`（2094）；

* 解析请求上下文 `_request_context_for_turn`（2119）与运行时上下文块（2121）；

* 处理可续接的 provider 会话状态 `provider_state`（2122–2169）；

* 用户消息早持久化（2170）；

* 最后构造 `ctx.transcript_input = self._build_transcript_input(ctx)`（2184）。

`_build_transcript_input`（行 694）把历史、当前文本、附件、会话摘要、上下文块、元数据收进一个 `TranscriptInput` 对象，作为交给拼装器的原料。

### 4.6 run 阶段：把 transcript 交给 Runner

`_run_turn`（2187）断言 `transcript_input` 已就绪后，调 `_run_agent_loop`（1063）。在 `_run_agent_loop` 里有两处关键衔接：



* 行 1113–1120：把 `ContextBuilder.build_transcript` 绑好本轮参数（渠道、工作区、是否含记忆、是否有 cron、MCP 服务清单），做成一个 `transcript_builder` 闭包；

* 行 1209–1220：组装 `AgentRunSpec`，把 `tools`、`runtime`、`transcript_input`、`transcript_builder` 一起交给 `self.runner.run(...)`。

也就是说：**Loop 负责把 "原料和拼装规则" 交给 Runner，Runner 在循环里按需调用拼装规则生成消息列表**。拼装规则具体产出什么，见下一节。

## 5. 上下文拼装（`context.py`）

### 5.1 原料容器：`TranscriptInput`（行 54）

对应上面 `_build_transcript_input` 产出的对象，字段就是拼装前的原始输入：



| 字段                       | 含义                   |
| ------------------------ | -------------------- |
| `history`                | 上一轮及更早的历史消息列表        |
| `current_message`        | 本轮用户文本（系统轮可为 `None`） |
| `media`                  | 附件图片路径列表             |
| `current_role`           | 当前消息角色，默认 `user`     |
| `session_summary`        | 压缩后的历史摘要             |
| `runtime_context_blocks` | 运行时上下文块（如显式技能注入）     |
| `input_metadata`         | 随消息带入的元数据            |

### 5.2 system prompt 的组成：`build_system_prompt`（行 88）

system prompt 不是一整段写死的字符串，而是按顺序拼装的若干片段，片段之间用 `\n\n---\n\n` 连接（147）。顺序如下：



1. **身份** `_get_identity`（149）：渲染 `agent/identity.md` 模板，带工作区路径、运行时环境（系统 / 架构 / Python 版本）、平台策略、渠道回复格式；

2. **引导文件** `_load_bootstrap_files`（192）：工作区里的 `AGENTS.md`、`SOUL.md`、`USER.md`（清单见行 74）；

3. **工具契约模板** `agent/tool_contract.md`（106）：告诉模型工具怎么调用、结果怎么回填；

4. **当前项目路径**（110–116）：当前工作区与默认工作区不同时追加；

5. **长期记忆** `memory.read_memory()`（118–124）；

6. **常驻技能**（126–132）：总是启用的技能内容；

7. **技能摘要**（134–139）：其余技能的索引，供模型按需显式加载；

8. **MCP 服务清单**（141–142）：当前挂载的 MCP server 信息；

9. **归档历史摘要**（144–145）：压缩后保留的旧会话要点。

### 5.3 transcript 结构：`build_transcript`（行 275）

最终发给模型的消息列表结构非常直白（297–314）：



```
messages = [
  {"role": "system",  "content": <上面拼出的 system prompt>},
  *history,                         # 历史消息原样展开
  <current 本轮消息>,               # build_current_message 构造
]
```

`build_messages`（228）是对外的兼容包装：内部仍调 `build_transcript`，再把末尾相邻同角色消息合并（259–273）。

### 5.4 当前消息：`build_current_message`（行 331）/ `build_user_content`（行 359）



* `build_current_message`：先把文本与图片交给 `build_user_content`，再追加运行时上下文块、按用户文本匹配出的显式技能上下文，写成一条 `user`（或指定角色）消息；

* `build_user_content`：纯文本直接返回字符串；有图片时转成 `image_url`（base64 data URL）+ `text` 的多模态块列表；图片缺失时在文本里标注不可用项，且不让后续图片顶替编号（389–395）。

### 5.5 数据流小结



```
session.get_history ──▶ ctx.history ─┐
ctx.msg.content / media ─────────────┼─▶ TranscriptInput ─▶ transcript_builder
session_summary / context_blocks ────┘                        │
                                                             ▼
                              ContextBuilder.build_transcript
                                                             │
                        system = 身份+引导文件+契约+记忆+技能+MCP+摘要
                                                             ▼
                              messages = [system, ...history, current]
                                                             ▼
                                              交给 AgentRunner（Day9）
```

## 6. 动手观察与自检

### 6.1 对照真实一轮

在 WebUI 里发一条需要读文件的消息（例如让它读 `D:\mcp-playground\notes.txt`），展开活动簇能看到 Tool search、Read text file 等记录。对照源码理解：这些发生在 **run 阶段**，而 system prompt 与历史早已在 **build 阶段**拼好。

### 6.2 可选：临时加阶段日志（看完撤掉）

想亲眼确认七阶段顺序，可在 `_run_turn_stage`（1845）入口临时加一行 `logger.info("stage {} start", name)`，跑一轮后看网关日志里的阶段顺序。**确认完务必撤掉**，不要把调试日志留在仓库改动里。

### 6.3 自检问题（能答上来再进入 Day9）



* 内置命令为什么不会先消耗一次模型请求？（提示：command 阶段在 build/run 之前，命中即返回 `ctx.outbound`）

* 新会话和续聊，`history` 分别从哪里来？（提示：restore 阶段读 `session.get_history`；新会话历史为空）

* system prompt 里哪几块来自工作区文件，哪几块来自内置模板？（提示：对照 5.2 的 9 个片段）

* `transcript_builder` 为什么是一个绑好参数的闭包，而不是在 Loop 里直接拼好 messages 传进去？（提示：Runner 内层循环在续轮、工具回填后可能要按最新状态重建消息列表）

## 7. 与 Day9 的分界

今天到此为止。以下内容属于 `runner.py`，**留到 Day9**：



* `_run_core` 内层循环入口与循环条件；

* `should_execute_tools`（何时继续调工具、何时收尾）；

* 助手消息入历史、工具结果回填历史的具体位置；

* `_request_model` / `_invoke_model` 的模型请求封装；

* 达到最大迭代次数后的兜底收尾 `_try_finalize_after_max_iterations`。

## 8. 易混点与提醒



* `loop.py` 很大，按本节行号跳读即可；不要试图逐行读完。

* `prepare_prompt` 是 Runner 暴露给 Loop 的预处理钩子（归一化历史、当前消息等），**不是模型请求**；真正发请求在 Runner 内部。

* `provider_state` 是支持会话状态续接的 provider 才用到的续聊基线；不理解细节不影响理解主链路，Day9 遇到再回看 4.5 节。

* 阶段断言（`require_runtime` / `require_session`）说明阶段顺序是强约束：跳过 build 直接 run 会抛异常。

## 9. 今日产出与下一步



* 在 [../进度日志.md](../进度日志.md) 补一行 Day8 记录；能默画第 3 节的分层图和第 5.5 节的数据流图；

* 下一步 Day9：钻进 `runner.py`，拆模型与工具的内层往返循环；

* 飞书渠道卡点（个人租户无法获取访问令牌，21001）仍挂起，不阻塞主线，恢复条件见 Day07 文档卡点表。