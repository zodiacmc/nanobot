# 基于 nanobot 学习 MCP 与 Agent 开发・学习总览

> 面向初学者：先会用，再懂原理，最后会扩展。本文基于本地仓库 
>
> `D:\my_project\nanobot`
>
> （v0.4.2，
>
> `custom`
>
>  分支）实测整理，源码路径均可直接回查。
> 配套示例代码见 
>
> [examples/](./examples/)
>
> ；每日细化任务后续拆成独立 Markdown，在本文件对应阶段挂链接。



***

## 0. 这份文档怎么用



* **第 1～3 节**：盘点现状，建立 Agent / MCP /nanobot 的概念地图，不碰源码也能看懂。

* **第 4～5 节**：顺着一条消息走一遍源码，搞清楚 Agent 循环和 MCP 接入分别在哪、怎么实现。

* **第 6 节**：五个阶段的动手路线，每阶段有目标、动作、验收标准、回读源码。

* **第 7～10 节**：命令速查、安全习惯、待你拍板的事项、官方中文文档索引。

建议顺序：先读 1～3 节建立全貌 → 按阶段 1 跑通一个现成 MCP → 再回读第 4 节源码 → 进入阶段 3 写自己的 server。



***

## 1. 当前项目状态盘点（2026-12-01 实测）



| 项目      | 现状                                                               |
| ------- | ---------------------------------------------------------------- |
| 仓库      | 本地克隆 HKUDS/nanobot，`custom` 分支（隔离自己的改动），`main` 跟踪上游              |
| 版本      | nanobot v0.4.2，源码可编辑安装在 `.venv`                                  |
| Python  | 3.13（`.venv\Scripts\python.exe`），venv 已建好                        |
| 当前模型    | Provider `longcat`（OpenAI 兼容接口），预设 `longcat`，模型 `LongCat-2.5`    |
| 已开工具    | 文件、Shell、网页搜索（duckduckgo + Jina Reader）、`my` 自检                  |
| **MCP** | **尚未接入**：`tools.mcpServers` 为空，这是阶段 1 的入口                        |
| 运行端口    | WebUI/WebSocket `127.0.0.1:8765`；网关健康检查 `127.0.0.1:18790/health` |
| 进度日志    | [进度日志.md](./进度日志.md) 已记到 Day4（认领项目 → 装依赖 → 配模型跑通问答 → 读项目地图）      |

> 入口校正：Day4 日志记的 
>
> `nanobot.cli.desktop_tui:main`
>
>  是
>
> **桌面 TUI 启动器**
>
> ；命令行总入口在 
>
> `pyproject.toml`
>
>  的 
>
> `[project.scripts]`
>
> ：
>
> `nanobot = "nanobot.cli.entry:main"`
>
> ，
>
> `nanobot-desktop-tui = "nanobot.cli.desktop_tui:main"`
>
> 。

常用自检命令（PowerShell，仓库根目录）：



```
# 用 venv 里的 Python 调模块，避免 PATH 里找不到 nanobot
& ".\.venv\Scripts\python.exe" -m nanobot --version
& ".\.venv\Scripts\python.exe" -m nanobot status
```



***

## 2. 先搞懂两个概念：Agent 是什么，MCP 是什么

### 2.1 Agent（智能体）

一句话：**大模型 + 工具 + 一个循环**。

纯大模型只能输出文字；Agent 在外面包一层循环：



1. 把用户消息、历史、可用工具清单发给模型；

2. 模型回复要么是最终答案，要么是一次 / 多次**工具调用请求**（function call）；

3. 程序执行这些工具，把结果回填进对话；

4. 再把新对话发给模型…… 直到模型不再调用工具、给出最终答案，或达到迭代上限。

关键认知：**模型本身不执行任何工具**，它只 "说" 自己想调哪个工具、参数是什么；执行、校验、回填都是外层程序（Agent 运行时）做的。nanobot 的 `AgentRunner` 就是这个外层循环。

### 2.2 MCP（Model Context Protocol，模型上下文协议）

一句话：**工具的标准化插座协议**。

没有 MCP 时，每个 Agent 框架要为每个外部工具单独写一套对接代码；有了 MCP：



* 工具方把能力包装成一个 **MCP Server**（声明有哪些工具、参数 schema、怎么调用）；

* Agent 作为 **MCP Client**，按协议发现工具、发起调用、拿回结果；

* 同一个 MCP Server 可以被任何支持 MCP 的客户端复用（Claude Desktop、Cursor、nanobot……）。

两种常见传输：



| 传输                              | 形态                     | 典型启动方式                         |
| ------------------------------- | ---------------------- | ------------------------------ |
| **stdio**                       | 本地子进程，标准输入输出走 JSON-RPC | `npx` / `uvx` / 本地 Python 命令启动 |
| **HTTP（Streamable HTTP / SSE）** | 远程服务，URL 对接            | 填 URL，可带 headers 或 OAuth       |

### 2.3 两者关系



```
用户消息
  → Agent 运行时（循环：调模型 → 执行工具 → 回填结果）
      ├─ 内置工具：文件 / Shell / 网页 / 定时任务 …（框架自带）
      └─ MCP 工具：通过 MCP Client 连到外部 MCP Server（第三方或自己写的）
```

Agent 是 "会干活的程序"，MCP 是 "给它接外部工具的统一接口"。本项目就是拿 nanobot 这个成熟 Agent 当参照，先会用它接 MCP，再读它的循环实现，最后自己动手写。



***

## 3. nanobot 在整个图景里的位置

### 3.1 运行结构



| 部分                   | 职责                                                   | 源码位置                                         |
| -------------------- | ---------------------------------------------------- | -------------------------------------------- |
| **Channel（渠道）**      | 把 WebUI / 终端 / Telegram / 飞书等入口的消息转成统一入站消息，再把回复发回原平台 | `nanobot/channels/`                          |
| **Bus（消息总线）**        | 入站 / 出站事件队列，渠道与 Agent 解耦                             | `nanobot/bus/`                               |
| **AgentLoop**        | 面向渠道的一轮编排：选会话、拼上下文、挂钩子、发布回复                          | `nanobot/agent/loop.py`                      |
| **AgentRunner**      | 面向模型的循环：调 Provider、执行工具、回填结果、判停                      | `nanobot/agent/runner.py`                    |
| **Provider**         | 模型后端适配（OpenAI 兼容 / Anthropic / Ollama /vLLM 等）       | `nanobot/providers/`                         |
| **Tools**            | 内置工具 + MCP 包装工具，统一注册进 ToolRegistry                   | `nanobot/agent/tools/`                       |
| **Memory / Session** | 长期记忆（工作区文件）与会话历史（SQLite）                             | `nanobot/agent/memory.py`、`nanobot/session/` |
| **Gateway**          | 常驻后台进程：托管渠道、WebSocket、定时任务、心跳、Dream                  | `nanobot/gateway/`                           |

### 3.2 命令入口



| 入口    | 命令                             | 用途            |
| ----- | ------------------------------ | ------------- |
| 单次提问  | `nanobot agent -m "Hello!"`    | 快速验证、脚本调用     |
| 交互终端  | `nanobot`（或 `nanobot agent`）   | 保留会话历史的命令行聊天  |
| WebUI | `nanobot webui`                | 浏览器工作台，自动起网关  |
| 后台网关  | `nanobot gateway --background` | 常驻服务、聊天平台、自动化 |

### 3.3 配置与工作区（默认 `~/.nanobot/`）



| 路径                                                    | 存什么                          |
| ----------------------------------------------------- | ---------------------------- |
| `~/.nanobot/config.json`                              | Provider、模型预设、渠道、工具、MCP、安全选项 |
| `~/.nanobot/workspace/`                               | 智能体状态：长期记忆、技能、心跳、定时任务、产物     |
| `~/.nanobot/sessions/<workspace-id>/sessions.sqlite3` | 会话历史                         |

区分两个工作区：**智能体工作区**（身份、记忆、技能）与 WebUI 里选中的**项目工作区**（`AGENTS.md`、相对文件路径、Shell 目录）。没单独选项目时两者同目录。



***

## 4. 源码地图：一条消息的完整旅程

### 4.1 端到端链路



```
Channel（CLI / WebUI / 聊天平台）
  → Bus（InboundMessage）
  → AgentLoop（选会话、拼上下文、挂钩子）
  → AgentRunner（模型/工具循环）
      ├─ Provider（调大模型，拿到回复或 tool_calls）
      └─ ToolRegistry（执行内置工具 / MCP 包装工具）
  → 结果回填 messages，继续下一轮
  → Bus（OutboundMessage）
  → Channel 发回用户
```

调试时先判断问题归属：渠道路由、会话、工作区、投递问题看 `loop.py`；模型调用、工具执行、流式、迭代上限问题看 `runner.py`。

### 4.2 关键文件索引



| 关注点            | 文件                                                  |
| -------------- | --------------------------------------------------- |
| 一轮对话编排         | `nanobot/agent/loop.py`                             |
| 模型 / 工具迭代循环    | `nanobot/agent/runner.py`                           |
| 上下文拼装与压缩       | `nanobot/agent/context.py`、`context_governance.py`  |
| 会话持久化          | `nanobot/session/state.py`、`sqlite_store.py`        |
| 长期记忆 / Dream   | `nanobot/agent/memory.py`                           |
| 工具抽象基类         | `nanobot/agent/tools/base.py`                       |
| 工具注册与执行        | `nanobot/agent/tools/registry.py`                   |
| 内置文件工具         | `nanobot/agent/tools/filesystem.py`                 |
| 内置 Shell 工具    | `nanobot/agent/tools/shell.py`                      |
| 网页搜索 / 抓取      | `nanobot/agent/tools/web.py`                        |
| **MCP 客户端与包装** | `nanobot/agent/tools/mcp.py`                        |
| Provider 注册表   | `nanobot/providers/registry.py`、`routing.py`        |
| 渠道基类           | `nanobot/channels/base.py`                          |
| 网关启动           | `nanobot/gateway/`、`nanobot/cli/gateway_runtime.py` |
| 源码导航索引         | [.agent/navigation.md](../.agent/navigation.md)     |
| 架构说明（英文）       | [docs/architecture.md](../docs/architecture.md)     |

### 4.3 Agent 循环（Runner）逐段拆解

核心在 `AgentRunner._run_core()`（`runner.py:376`），骨架对应下面这段伪代码：



```
iteration = 0
while iteration < max_iterations:
    1. 收拢本轮注入的追加消息（用户中途补发、子任务结果）
    2. 拼装发给模型的消息（历史 + 系统提示 + 工具定义）
    3. 调 Provider，拿到 response（文本 / reasoning / tool_calls）
    4. 若 response 不需要工具 → 记录最终答案，结束循环
    5. 若需要工具：
       a. 把带 tool_calls 的助手消息写入历史
       b. 并发/顺序执行工具调用（ToolRegistry.execute）
       c. 每个结果包装成 role=tool 的消息回填历史
    6. iteration += 1，回到第 2 步
循环结束：正常完成 / 达到迭代上限 / 出错 / 被取消
```

对应源码位置：



* 循环入口：`runner.py:483` 的 `while (iteration + 1 < spec.max_iterations ...)`

* 调模型：`_request_model()` → `_invoke_model()`（`runner.py:1030`、`971`）

* 判断是否执行工具：`response.should_execute_tools`（`runner.py:550`）

* 助手消息入历史：`build_assistant_message(...)`（`runner.py:555`）

* 工具结果回填：`role: "tool"` 消息（`runner.py:595`）

* 迭代上限后的收尾：`_try_finalize_after_max_iterations()`（`runner.py:1335`）

> 阅读建议：第一遍只跟踪 
>
> `_run_core`
>
>  的主流程，忽略压缩、注入、断点续跑、用量统计这些分支；跑通阶段 1 后再回头补读。

### 4.4 工具契约：Tool / ToolRegistry / ToolResult

所有工具（内置和 MCP）实现同一个抽象接口，见 `tools/base.py`：



| 成员                            | 作用                                  |
| ----------------------------- | ----------------------------------- |
| `name`                        | 工具名，模型 function call 时用这个名字         |
| `description`                 | 告诉模型这个工具干什么                         |
| `parameters`                  | 参数的 JSON Schema（OpenAI function 格式） |
| `async def execute(**kwargs)` | 真正执行，返回文本或 `ToolResult.error(...)`  |
| `read_only` / `exclusive`     | 是否只读、能否与其他工具并发                      |

`ToolRegistry`（`tools/registry.py`）负责：



* `register(tool)` 登记工具；

* `get_definitions()` 把所有工具转成模型需要的 function schema 列表（内置工具按名排序在前，`mcp_` 前缀的 MCP 工具排后）；

* `prepare_call()` 按名查找、校验参数（JSON Schema，不通过则返回可让模型纠正的错误）；

* `execute()` 执行并把异常转成 `ToolResult.error`。

`ToolResult` 是带 `is_error` 标记的字符串子类；失败时用 `Tool.error("...")` 返回，模型会据此决定重试或换方案。

### 4.5 Provider 抽象

Provider 把各家模型 API 归一化成统一的请求 / 响应结构。选择顺序：预设指定 Provider → `auto` 时按模型名、API Key、本地 base URL 推断。大部分托管服务走 OpenAI 兼容实现（`openai_compat_provider.py`），Anthropic / Azure / Bedrock / Codex / Copilot 有专用适配。本项目用的 `longcat` 就是 OpenAI 兼容通道。



***

## 5. MCP 在 nanobot 中的实现

### 5.1 连接方式

配置写在 `config.json` 的 `tools.mcpServers.<名字>` 下：



```
{
  "tools": {
    "mcpServers": {
      "本地服务名": {
        "command": "npx",
        "args": ["-y", "some-mcp-package", "参数"],
        "env": { "TOKEN": "${ENV_VAR}" },
        "enabledTools": ["tool_a"],
        "toolTimeout": 30
      },
      "远程服务名": {
        "url": "https://example.com/mcp/",
        "headers": { "Authorization": "Bearer xxx" },
        "auth": "oauth"
      }
    }
  }
}
```

### 5.2 配置字段全表



| 字段                 | 适用传输     | 说明                                                         |
| ------------------ | -------- | ---------------------------------------------------------- |
| `command` + `args` | stdio    | 启动本地进程的命令与参数（`npx`/`uvx`/Python 脚本）                        |
| `env`              | stdio    | 传给子进程的环境变量；支持 `${ENV_VAR}` 占位，**不要把密钥写进命令参数**              |
| `url`              | HTTP/SSE | 远程 MCP 端点                                                  |
| `headers`          | HTTP     | 静态请求头                                                      |
| `auth: "oauth"`    | HTTP     | 走浏览器 OAuth 授权；凭据存在数据目录 `auth/mcp.json`，**不写入 config.json** |
| `enabledTools`     | 两者       | 白名单：只注册列出的工具；省略或 `["*"]` 全量；`[]` 一个都不注册。接受原始工具名或包装名        |
| `toolTimeout`      | 两者       | 单次调用超时秒数，默认 30，慢服务调大                                       |

### 5.3 工具如何被包装进 Registry

`tools/mcp.py` 里 `MCPToolWrapper` 实现了第 4.4 节的 `Tool` 接口：



* 工具名规范化为 `mcp_<server名>_<原始工具名>`（`mcp.py:732`）；

* 输入 schema 归一化成 OpenAI 兼容格式（`_normalize_schema_for_openai`）；

* `execute()` 里调 `session.call_tool(原始名, arguments=kwargs)`（`mcp.py:768`），把 MCP 返回内容渲染成文本；`isError` 映射成 `ToolResult.error`。

也就是说：**对 AgentRunner 而言，MCP 工具和内置工具没有区别**，都是 Registry 里一个 `Tool` 实例；区别只在执行时 MCP 多一跳网络 / 子进程调用。

MCP 连接是应用层持有生命周期：组合根创建 `MCPProvider`，共享同一个 `ToolRegistry`，使用前 `connect()`，关闭时 `aclose()`；AgentLoop 本身不管 MCP 连接的启停。

### 5.4 安全边界



* stdio MCP 会启动本地进程，启用前核对命令和参数；

* HTTP/SSE MCP 有 SSRF 检查：[localhost](https://localhost)、私有 IP、云元数据地址默认拦截，确需放行走 `tools.ssrfWhitelist`（建议单主机 CIDR，如 `127.0.0.1/32`）；

* 密钥优先走环境变量或 OAuth，不要提交进仓库；

* `enabledTools` 按最小权限开放，不要默认全量。



***

## 6. 分阶段动手路线

### 阶段 1：接一个现成 MCP Server（先会用）

**目标**：让 nanobot 用上第一个外部 MCP 工具，跑通 "发现 → 调用 → 回填" 整条链。

**动作**：



1. 选一个零密钥的本地 stdio 服务练手，例如 filesystem（需要本机 Node/npx，已在 PATH）：

* 准备一个练习目录，如 `D:\mcp-playground`，别放私人文件。

1. 方式 A（WebUI）：**Apps → 工具 → MCP → Add MCP server**，选自定义 stdio，填命令与参数，保存后按提示重启。

2. 方式 B（手改配置）：把下面片段合并进 `~/.nanobot/config.json` 的 `tools.mcpServers`：



```
"filesystem": {
  "command": "npx",
  "args": ["-y", "@modelcontextprotocol/server-filesystem", "D:\\mcp-playground"],
  "enabledTools": ["read_text_file"]
}
```

> 工具名随包版本不同：新版为 
>
> `read_text_file`
>
> ，旧版为 
>
> `read_file`
>
> ，以 Apps 里实际列出的原始工具名为准。细化步骤见 
>
> [Day06](./days/Day06-接入第一个MCP.md)
>
> 。



1. 重启网关：`nanobot gateway restart`（或重开 WebUI）。

2. 验证：在练习目录放一个 `notes.txt`，聊天里 `@filesystem` 让它读文件并复述内容。

**验收**：回复中能看到 MCP 工具调用记录，成功读到文件内容；`enabledTools` 里没列的工具不会出现在清单里。

**回读源码**：`tools/mcp.py` 的 `MCPToolWrapper`；配置加载看 `config/loader.py`。

**常见卡点**：npx 首次下载包慢 → 检查网络 / 代理；命令在 nanobot 之外先手动跑一遍确认可用；HTTP 本地地址被 SSRF 拦截 → 查 `ssrfWhitelist`。

### 阶段 2：精读 Agent 循环源码（懂原理）

**目标**：不依赖 nanobot 文档，能在源码里指出一轮对话每一步在哪发生。

**动作清单**（按顺序读，每读完一条用自己的话记一行笔记到进度日志）：



1. `agent/loop.py`：入站消息如何进入一轮编排；会话与工作区如何选定。

2. `agent/context.py`：系统提示、历史、工具定义、技能如何拼成请求。

3. `agent/runner.py::_run_core`：对照第 4.3 节伪代码，标注每个循环步骤对应的行号。

4. `providers/base.py`：Provider 统一接口；再看一个 OpenAI 兼容实现。

5. `agent/tools/registry.py`：工具查找、schema 校验、执行与错误包装。

6. `session/`：历史如何落 SQLite、上下文超长如何压缩。

**验收**：能回答 —— 模型返回 tool\_calls 后，结果是怎么回填给模型的？迭代上限到了之后发生什么？工具参数校验失败返回什么？

### 阶段 3：自己写一个 MCP Server（会扩展）

**目标**：用官方 MCP Python SDK 写一个本地 stdio Server，注册进 nanobot 并被调用。

**示例**：[examples/mcp-math-server.py](./examples/mcp-math-server.py)，提供 `add` / `multiply` 两个工具。

**动作**：



1. 在 `.venv` 里确认 MCP SDK 可用（已装好）。

2. 运行示例文件，先用 MCP 自带方式自测；

3. 在 `config.json` 接入（stdio，命令指向 venv 的 Python，脚本用绝对路径）：



```
"math": {
  "command": "D:\\my_project\\nanobot\\.venv\\Scripts\\python.exe",
  "args": ["D:\\my_project\\nanobot\\doc\\examples\\mcp-math-server.py"],
  "enabledTools": ["add", "multiply"]
}
```



1. 重启网关，聊天里让它算 `123 × 456`，确认走的是你的 server。

**验收**：工具名在 nanobot 里显示为 `mcp_math_add` / `mcp_math_multiply`；改一处工具描述或参数，重启后生效。

**回读源码**：对照 `tests/tools/test_mcp_schema_integration.py` 里 FastMCP 的用法；理解 schema 如何被 `_normalize_schema_for_openai` 转换。

### 阶段 4：写一个 nanobot 内置工具 / 技能

**目标**：不经过 MCP，直接按 nanobot 工具契约加一个能力；再体会 Skill（纯提示词包）与 Tool（可执行代码）的区别。

**内置工具骨架**（继承 `Tool`，参照 `tools/base.py`）：



```
from nanobot.agent.tools.base import Tool, ToolResult, tool_parameters

@tool_parameters({
    "type": "object",
    "properties": {"text": {"type": "string", "description": "要处理的文本"}},
    "required": ["text"],
})
class EchoTool(Tool):
    @property
    def name(self) -> str:
        return "echo"

    @property
    def description(self) -> str:
        return "把输入文本原样返回，用于练习工具开发"

    async def execute(self, text: str) -> Any:
        if not text:
            return ToolResult.error("text 不能为空")
        return f"echo: {text}"
```

**Skill 路线**：在工作区 `skills/` 下放一个 `SKILL.md`，用自然语言写清触发条件与步骤；Skill 不跑代码，只是按需加载给模型的指引。参考内置技能 `nanobot/skills/` 目录。

**验收**：能说清什么时候该写 Tool（需要执行代码 / 访问系统），什么时候该写 Skill（流程指引、领域知识）。

### 阶段 5：脱离框架手写最小 Agent 循环（吃透原理）

**目标**：不依赖 nanobot，用 OpenAI 兼容 SDK 写一个能调工具的最小 Agent，回头对照 nanobot 的实现差异。

**参考骨架**：[examples/minimal\_agent.py](./examples/minimal_agent.py)。核心就是第 2.1 节那张循环图：定义工具 schema → 循环调模型 → 有 tool\_calls 就执行回填 → 无工具调用则输出答案。

**对照思考**：nanobot 在这个骨架之上多做了什么？（会话持久化、上下文压缩、并发工具、错误恢复、子代理、记忆、渠道投递、安全沙箱……）列成清单，就是你理解框架深度的检查表。



***

## 7. 常用命令与排查



| 目的               | 命令                                                                                |
| ---------------- | --------------------------------------------------------------------------------- |
| 查版本              | `nanobot --version`                                                               |
| 查配置 / 工作区 / 模型状态 | `nanobot status`                                                                  |
| 单次测试             | `nanobot agent -m "Hello!"`                                                       |
| 起 WebUI          | `nanobot webui`                                                                   |
| 后台网关             | `nanobot gateway --background` / `status` / `logs` / `restart` / `stop`           |
| 终端向导配模型          | `nanobot onboard --wizard`                                                        |
| 看渠道状态            | `nanobot channels status`                                                         |
| Python 单测（源码根目录） | `uv run --no-sync python -m pytest tests/tools/test_mcp_schema_integration.py -v` |

排查顺序：`--version` → `status` → `agent -m "Hello!"` 隔离问题；模型 401 / 密钥不匹配；模型 ID 与 Provider 不对应；WebUI 打不开查 8765 端口（不是 18790）；MCP 问题先在 nanobot 之外手动跑通启动命令，再看网关 `--verbose` 日志。



***

## 8. 安全与习惯



* **密钥不进仓库**：`~/.nanobot/config.json` 里的 API Key 不要贴进文档 / 截图 /git；仓库已忽略 `.env`、`.nanobot/`、`.venv/`。示例配置一律用占位符。

* stdio MCP 命令先审计再启用；HTTP MCP 只连可信端点。

* 练习用独立目录 / 独立工作区，别拿私人文件做工具测试。

* 改动在 `custom` 分支进行；上游更新走 `main` 合并，不要把本地配置和密钥提交上去。

* 工具遵循最小权限：`enabledTools` 白名单、工作区限制、Shell 沙箱按需开启。



***

## 9. 已确认的学习决策（2026-12-01）



| 项         | 结论                                                                 |
| --------- | ------------------------------------------------------------------ |
| 推进节奏      | 循序渐进：阶段 1 会用 → 阶段 2 读源码 → 阶段 3 写 MCP → 阶段 4 写工具 / 技能 → 阶段 5 手写最小循环 |
| 模型        | 现阶段继续用云端 longcat（LongCat-2.5，OpenAI 兼容）；暂不接本地 Ollama               |
| 自研 MCP 方向 | 先跑通本地示例（计算器），再做一个以后用得上的实用方向（读本地笔记 / 查天气 / 调常用 API，选题在 Day12 前定）    |
| 聊天平台      | 纳入路线，阶段 1 后试接飞书渠道；配不通就记录卡点，不阻塞主线                                   |
| 文档粒度      | 按 Day 编号每天一篇独立 Markdown，放在 [days/](./days/) 下，本表挂链接；当天任务推进后再细化当天文档 |

### 每日计划索引



| Day   | 阶段     | 主题                                                                  | 文档                                | 状态  |
| ----- | ------ | ------------------------------------------------------------------- | --------------------------------- | --- |
| Day6  | 阶段 1   | 接入第一个现成 MCP Server（filesystem，stdio，只读练习目录）；扩展接入自研 math server | [Day06](./days/Day06-接入第一个MCP.md) | 已完成 |
| Day7  | 阶段 1.5 | 试接飞书渠道，跑通私聊消息；`nanobot plugins enable feishu`                       | [Day07](./days/Day07-接入飞书渠道.md) | 卡点挂起 |
| Day8  | 阶段 2   | 读 AgentLoop 与上下文拼装：`agent/loop.py`、`agent/context.py`               | [Day08](./days/Day08-读懂AgentLoop编排与上下文.md) | 已完成 |
| Day9  | 阶段 2   | 读 AgentRunner 循环：`agent/runner.py::_run_core`，对照伪代码标行号              | （推进到当天再写）                         | 计划  |
| Day10 | 阶段 2   | 读 Provider 适配与 ToolRegistry：`providers/base.py`、`tools/registry.py` | （推进到当天再写）                         | 计划  |
| Day11 | 阶段 3   | 跑通本地示例 MCP Server（math）并接入 nanobot                                  | （推进到当天再写）                         | 计划  |
| Day12 | 阶段 3   | 做一个实用方向的自研 MCP Server                                               | （推进到当天再写）                         | 计划  |
| Day13 | 阶段 4   | 写内置工具 EchoTool；对比 Skill 与 Tool 的适用边界                                | （推进到当天再写）                         | 计划  |
| Day14 | 阶段 5   | 跑通 `examples/minimal_agent.py`，列 nanobot 差异清单                       | （推进到当天再写）                         | 计划  |



***

## 10. 官方中文文档索引（仓库内 `docs-zh/`）



| 主题              | 文档                                                                                    |
| --------------- | ------------------------------------------------------------------------------------- |
| 快速开始            | [getting-started/quick-start.md](../docs-zh/getting-started/quick-start.md)           |
| 核心概念            | [use-nanobot/concepts.md](../docs-zh/use-nanobot/concepts.md)                         |
| 配置 MCP 工具       | [guides/configure-mcp-tools.md](../docs-zh/guides/configure-mcp-tools.md)             |
| MCP 预设服务清单      | [use-nanobot/mcp-presets.md](../docs-zh/use-nanobot/mcp-presets.md)                   |
| 完整配置参考（含 MCP 段） | [use-nanobot/configuration.md](../docs-zh/use-nanobot/configuration.md)               |
| 服务商与模型          | [use-nanobot/providers-and-models.md](../docs-zh/use-nanobot/providers-and-models.md) |
| 个人 Agent 搭建示例   | [guides/build-a-personal-ai-agent.md](../docs-zh/guides/build-a-personal-ai-agent.md) |
| Python SDK      | [advanced/python-sdk.md](../docs-zh/advanced/python-sdk.md)                           |
| 记忆机制            | [use-nanobot/memory.md](../docs-zh/use-nanobot/memory.md)                             |
| 自动化任务           | [use-nanobot/automations.md](../docs-zh/use-nanobot/automations.md)                   |
| 故障排查            | [advanced/troubleshooting.md](../docs-zh/advanced/troubleshooting.md)                 |
| 架构（英文源码向）       | [docs/architecture.md](../docs/architecture.md)                                       |