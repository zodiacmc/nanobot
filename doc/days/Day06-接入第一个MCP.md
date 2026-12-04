# Day06 · 接入第一个现成 MCP Server

> 阶段 1（先会用）。目标：让 nanobot 通过 MCP 连上一个外部工具，跑通"发现工具 → 模型发起调用 → 执行 → 结果回填 → 给出回复"整条链。
>
> 上级文档：[`../MCP-Agent学习总览.md`](../MCP-Agent学习总览.md) 第 5、6 节。

## 1. 今日目标与验收标准

**做完后你应该能：**

- 在 `config.json`（或 WebUI）里登记一个 stdio 类型的 MCP Server；
- 重启网关后，该 Server 的工具出现在 Agent 可用工具清单里；
- 在聊天中让 Agent 读取练习目录里的文件，并成功复述内容；
- 说清楚 MCP 工具在 nanobot 里叫什么名字、和内置工具走的是不是同一条执行链路。

**验收清单（逐条打勾）：**

- [ ] 练习目录与样例文件已建好；
- [ ] MCP Server 已登记，`enabledTools` 只开放只读工具；
- [ ] 网关重启后工具注册成功（WebUI 的 Apps → MCP 显示已连接，或网关日志无报错）；
- [ ] 提问后能看到工具调用记录，回复正确读出文件内容；
- [ ] 没在白名单里的工具不会出现在清单中。

## 2. 前置检查

在仓库根目录 `D:\my_project\nanobot` 打开 PowerShell：

```powershell
# 1. nanobot 版本与当前模型/配置状态
& ".\.venv\Scripts\python.exe" -m nanobot --version
& ".\.venv\Scripts\python.exe" -m nanobot status

# 2. Node / npx 可用（stdio MCP 靠 npx 拉起本地进程）
node --version
npx --version
```

预期：nanobot v0.4.2；status 显示 Config、Workspace 正常、模型为 longcat；node 与 npx 有版本号输出。

> 如果 `nanobot status` 里模型或配置异常，先修好再继续 MCP，不要一次叠加多个问题。

## 3. 步骤 1：建练习目录和样例文件

不要在私人目录上练手。新建一个独立目录，例如 `D:\mcp-playground`，放一个纯文本样例：

```powershell
New-Item -ItemType Directory -Force "D:\mcp-playground"
@"
项目：Atlas
下次评审：星期二
负责人：练习用占位内容
"@ | Set-Content -Encoding UTF8 "D:\mcp-playground\notes.txt"
```

## 4. 步骤 2：登记 MCP Server

二选一即可。**方式 A（WebUI，推荐先试）**：

1. 启动 WebUI：`& ".\.venv\Scripts\python.exe" -m nanobot webui`
2. 进入 **Apps（应用）→ 工具 → MCP → Add MCP server**；
3. 选自定义 **stdio**，填写：
   - 命令（command）：`npx`
   - 参数（args）：`-y` `@modelcontextprotocol/server-filesystem` `D:\mcp-playground`
   - 启用工具（enabledTools）：只填只读工具，新版包是 `read_text_file`（旧版叫 `read_file`，以 Apps 里实际列出的工具名为准）
4. 保存，按提示重启网关。

**方式 B（手改配置文件）**：打开 `$HOME\.nanobot\config.json`，在 `tools.mcpServers` 下合并下面片段（注意是合并，不要整份替换现有配置）：

```json
{
  "tools": {
    "mcpServers": {
      "filesystem": {
        "command": "npx",
        "args": [
          "-y",
          "@modelcontextprotocol/server-filesystem",
          "D:\\mcp-playground"
        ],
        "enabledTools": ["read_text_file"]
      }
    }
  }
}
```

> 工具名版本差异：新版 `server-filesystem` 读文件工具为 `read_text_file`；更早版本为 `read_file`。若白名单写的名字在清单里不存在，该工具会被跳过——以 Apps → MCP 里实际列出的原始工具名为准。

字段对照（详见总览 5.2）：

| 字段 | 作用 |
| --- | --- |
| `command` + `args` | stdio 启动命令与参数；npx 首次运行会下载对应包 |
| `enabledTools` | 工具白名单；只开放 `read_file`，不暴露写/删能力 |
| （可选）`toolTimeout` | 单次调用超时秒数，默认 30；慢服务再调大 |

## 5. 步骤 3：重启网关，确认工具注册

```powershell
& ".\.venv\Scripts\python.exe" -m nanobot gateway restart
& ".\.venv\Scripts\python.exe" -m nanobot gateway status
```

确认方式：

- WebUI：Apps → MCP 里该服务显示已连接；工具清单里能看到包装后的工具名；
- 命令行：有疑问时用 `& ".\.venv\Scripts\python.exe" -m nanobot gateway logs` 看启动日志。

MCP 工具在 nanobot 里会被改名成 `mcp_<服务名>_<原始工具名>`，所以这里读到的工具名类似 `mcp_filesystem_read_text_file`（旧版为 `mcp_filesystem_read_file`）。

## 6. 步骤 4：聊天里调用测试

1. 在 WebUI 新建话题，工作区目录可以仍选练习目录 `D:\mcp-playground`；
2. 发送（可 `@filesystem` 提及该服务）：

   ```text
   读取 notes.txt，告诉我项目名称和下次评审是星期几，不要修改文件。
   ```

3. 观察回复过程：这条回合在消息下方会出现一条「查看过程 / 已处理」的小条（默认折叠，不是一直铺开），点开展开后能看到一次「工具调用」——`mcp_filesystem_read_text_file`（旧版工具名 `read_file`），工具结果回填后模型给出答案，包含 **Atlas** 和 **星期二**。
   - 想默认铺开：设置 → 外观 → 处理过程（activityMode）→ 选「展开」；否则每次手动点小条即可。
   - 注意：用命令行 `nanobot agent -m "..."` 跑的是独立进程，那次活动记录不一定出现在浏览器的 WebUI 会话里；要在界面上观察，就在 WebUI 输入框里重新发同一条消息。

### 6.1 扩展练习：把本地自研的 math server 接进 nanobot

现成包接通过后，再把自己写的最小 server 接进来，体会"自研 server 和第三方包在配置层没有区别"。示例脚本在 [`../examples/mcp-math-server.py`](../examples/mcp-math-server.py)，用 FastMCP 写了两个工具：`add`（加法）、`multiply`（乘法），stdio 传输。

1. 先在 venv 里自测脚本可被拉起、工具能列出：

   ```powershell
   & ".\.venv\Scripts\python.exe" -c "import importlib.util; s=importlib.util.spec_from_file_location('m','doc/examples/mcp-math-server.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); print(list(m.mcp._tool_manager._tools))"
   # 预期输出: ['add', 'multiply']
   ```

2. 在 `config.json` 的 `tools.mcpServers` 下追加 `math`（同样是 stdio，只是 `command` 指向自己的 venv python，`args` 指向自己的脚本）：

   ```json
   "math": {
     "command": "D:\\my_project\\nanobot\\.venv\\Scripts\\python.exe",
     "args": ["D:\\my_project\\nanobot\\doc\\examples\\mcp-math-server.py"],
     "enabledTools": ["add", "multiply"]
   }
   ```

3. 重启网关，看日志预期：`MCP server 'math': connected, 2 capabilities registered`，`MCP connected servers: ['filesystem', 'math']`。

4. 聊天里发：

   ```text
   请调用 math MCP 工具计算：158 加 264，以及 12 乘 7。把两个算式和结果分别报给我。
   ```

   预期：模型先 `tool_search` 命中 `mcp_math_add`、`mcp_math_multiply`，两个调用相互独立会并行发起，回填后给出 **158 + 264 = 422**、**12 × 7 = 84**。

要点：

- 自研 server 对外工具名同样被包装成 `mcp_math_add` / `mcp_math_multiply`；
- Windows 下 `command`、`args` 用绝对路径，JSON 里反斜杠要写成 `\\`；脚本所在环境必须能 `import mcp`（本仓库 `.venv` 已装 mcp SDK 1.30.0）；
- 配置层只有"怎么把子进程拉起来"，不关心子进程内部是 FastMCP、原生 SDK 还是别的语言实现。

## 7. 原理对照（回读源码）

跑完后带着这几个问题回读，不用逐行：

- 工具是怎么从 MCP 服务包装成 nanobot 内部工具的：`nanobot/agent/tools/mcp.py` 的 `MCPToolWrapper`（工具名前缀 `mcp_<server>_<tool>`，schema 归一化，`execute` 里 `session.call_tool(...)`）；
- 包装后的工具和内置工具是否走同一条执行链：`nanobot/agent/tools/registry.py` 的 `register / prepare_call / execute`；
- 配置从哪里加载：`nanobot/config/loader.py`。

一句话结论：**对 AgentRunner 而言，MCP 工具和内置工具没有区别**，都是 Registry 里一个 `Tool` 实例；区别只在执行时 MCP 多一跳本地子进程（stdio）调用。

## 8. 卡点排查

| 现象 | 先查什么 |
| --- | --- |
| 工具没出现在清单里 | 网关是否重启；`enabledTools` 是否把工具名写错；服务是否启动失败 |
| npx 首次下载很慢 | 网络/代理；可先在终端手动跑一次 `npx -y @modelcontextprotocol/server-filesystem D:\mcp-playground` 验证包能拉起 |
| 401 / 模型不回复 | 与 MCP 无关，先回到 `nanobot agent -m "Hello!"` 验证模型通道 |
| 提示路径不存在 | 练习目录路径写错或没建；`args` 里的路径要与实际一致 |
| 想开放写工具 | 先确认风险；把对应工具名加入 `enabledTools`，并在练习目录操作 |
| HTTP 类 MCP 连不上 | 本地/私有地址默认被 SSRF 拦截，需 `tools.ssrfWhitelist` 放行；stdio 不受此限制 |

排查顺序：先在 nanobot 之外手动跑通启动命令 → 再看网关 `--verbose` 日志 → 最后才怀疑 Agent 逻辑。

## 9. 今日笔记与下一步

在 [`../进度日志.md`](../进度日志.md) 追加 Day6 记录：动作、截图、踩的坑、结论。

**下一步 Day7**：试接飞书渠道，把同一个 Agent 从聊天软件里叫醒；配不通就记录卡点，不阻塞主线。
