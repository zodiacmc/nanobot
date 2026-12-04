# CLI 命令参考

已经知道要做什么、需要确认命令写法时，请查阅本页。第一次运行请先看[快速开始](../getting-started/quick-start.md)。

## 按目标选择命令

| 目标 | 命令 | 说明 |
| --- | --- | --- |
| 检查安装 | `nanobot --version` | 失败时尝试原安装环境中的 `python -m nanobot --version` |
| 升级普通 Python 虚拟环境 | `nanobot update` | 安装 PyPI 最新稳定版；其他安装方式走[对应升级路径](../advanced/updating.md#installation-owners) |
| 创建或刷新配置 | `nanobot onboard` | 创建 `~/.nanobot/config.json` 和 `~/.nanobot/workspace/` |
| 非交互刷新配置 | `nanobot onboard --refresh` | 保留已有值，不询问，补充缺失默认字段 |
| 使用设置向导 | `nanobot onboard --wizard` | 根据提示设置，无需手动编辑 JSON |
| 打开浏览器工作台 | `nanobot webui` | 准备本地 WebUI 设置、启动网关并打开浏览器 |
| 不调用模型地检查就绪状态 | `nanobot status` | 汇总配置与工作区，验证当前供应商和模型设置 |
| 发送测试消息 | `nanobot -m "Hello!"` | 确认安装、配置、供应商、模型及工作区能完成一次回复 |
| 终端聊天 | `nanobot` | 交互式本地聊天；`nanobot agent` 仍可作为显式入口 |
| 直接运行网关 | `nanobot gateway` | 用于 WebUI、聊天渠道、定时任务和心跳的运维入口 |
| 投递本地触发器消息 | `nanobot trigger <id> "message"` | 先在目标聊天中用 `/trigger <name>` 创建触发器 |
| 检查渠道配置 | `nanobot channels status` | 可在启动网关前检查 |
| 管理可选功能 | `nanobot plugins list` | 查看可启用的渠道和可选能力 |
| 登录二维码/OAuth 渠道 | `nanobot channels login <channel>` | 用于 WhatsApp、微信等 |
| 登录 OAuth 模型供应商 | `nanobot provider login <provider>` | 用于 OpenAI Codex、xAI 订阅和 GitHub Copilot |

## 全局选项

```bash
nanobot --help
nanobot --version
nanobot --home ~/.nanobot-work onboard
python -m nanobot --help
python -m nanobot --version
```

包已安装但 `nanobot` 不在 `PATH` 中时，可在原安装的 Python 环境中使用 `python -m nanobot ...`。

`--home <directory>` 是全局选项，放在子命令前。它选择 `<directory>/config.json` 和默认的 `<directory>/workspace/`；显式 `--config` 与工作区设置仍生效。运行数据目录和端口选择见[多实例运行](../advanced/multiple-instances.md)。`-h` 和 `--help` 显示帮助。

### 与 Nanobot Desktop 共存

Nanobot Desktop 是独立安装，不会随 Python 包一起安装。如果兼容的 Desktop 实例已运行且通过认证，交互式执行不带参数的 `nanobot` 或 `nanobot webui` 会询问使用哪个安装。用方向键选择、`Enter` 确认；`Ctrl+C` 取消，不启动或连接任一安装。Desktop 不存在或不可用时，命令显示当前 Python 可执行文件并继续使用该安装。

选择 Desktop 后，打开的是它已有的浏览器工作台或终端连接，不会在两套安装之间复制设置、凭据或历史。关闭客户端不会停止 Desktop。不兼容或断连时，本次调用报错结束，不会静默启动 Python 替代进程，也不会重放结果不明的任务。提示终端协议过旧时，按要求更新两端。

明确使用 `nanobot agent` 可选择 Python 安装。显式选项和子命令，包括 `nanobot webui --no-open`、配置/工作区选择器和网关管理命令，保持 Python 语义，不出现选择器。选择不会被记住。浏览器通过平台的受保护启动方式打开，不在浏览器命令参数中暴露登录凭据；启动失败时按错误提示处理，不要把带凭据的地址传给 shell 命令。

## 常用写法

### 升级

```bash
nanobot update --check       # Check the latest stable PyPI release; do not install
nanobot update               # Install it in an ordinary Python venv
nanobot update --dev         # Update source and prepare its matching interfaces
nanobot update --plan        # Save an exact review; do not install or restart
```

前两条命令面向 PyPI 稳定版，不读取已保存的 Preview 订阅。`--dev`（别名 `--update-dev`）选择源码，不是 Preview。`--plan --channel stable` 或 `--plan --channel preview` 检查对应渠道，但不修改订阅；`--channel` 必须与 `--plan` 一起使用。`nanobot update` 不会执行已保存的计划。

原地升级前，备份配置、工作区和聊天历史，停止所有共享该 Python 环境的进程。新版本可能迁移数据。uv、pipx、容器、系统包和 Desktop 应使用[各自的升级路径](../advanced/updating.md#installation-owners)，不要用 pip 覆盖管理器维护的环境。已满足要求的依赖会保留。

源码升级需要 Git。已有可编辑检出会将当前分支快进到其上游；本地修改、分离 HEAD 和分叉需要手动处理。从软件包运行 `--dev` 会在 `~/.nanobot/src/` 下创建跟踪官方 `main` 的可编辑源码安装，按需下载固定版本的 Bun，不要求 Node。返回发行版时，应安装到另一个环境并从源码目录之外启动；不支持原地从源码切回发行包。

安装后重启 nanobot，确认**运行中的网关**版本和行为。CLI 检查的是安装，不代表正在运行的进程已经更新。降级需显式 `--allow-downgrade`，并准备与旧版本兼容的数据备份。

CLI 原地升级不会自动回滚。安装失败或中断会在 `~/.nanobot/run/` 留下未完成标记。停止 nanobot 后，从同一环境重试。Windows 上先停止占用安装文件的进程，再用该环境的 `python -m nanobot update` 重试；源码更新加上 `--dev`。

WebUI 的 **Settings → About** 使用独立的“检查、确认、更新并重启”流程；不支持直接更新的安装会显示所属管理器的操作说明。Preview 选择、恢复和权限限制见[升级 nanobot](../advanced/updating.md)。源码升级仍只通过 CLI。用 `nanobot update --job <plan-id>` 查看已保存的 WebUI 作业；[显式重试交接](../advanced/updating.md#explicit-recovery-before-package-mutation)需要再次确认且安装仍完整，不是安装失败后的修复方法。

日常命令通常使用默认配置和工作区。多实例或高级运行时明确指定：

```bash
nanobot agent --config ./bot-a/config.json --workspace ./bot-a/workspace -m "Hello"
nanobot gateway --config ./bot-a/config.json --workspace ./bot-a/workspace
```

长期运行进程可加 `--verbose` 查看日志：

```bash
nanobot gateway --verbose
```

在终端按 `Ctrl+C` 停止前台 `nanobot gateway`。以 `--background` 启动的网关用 `nanobot gateway stop` 停止。

## 初始设置

| 命令 | 作用 |
| --- | --- |
| `nanobot onboard` | 初始化或刷新默认配置和工作区 |
| `nanobot onboard --refresh` | 不询问，保留已有设置并补充默认项 |
| `nanobot onboard --wizard` | 运行交互设置向导 |
| `nanobot onboard --config <path> --workspace <path>` | 初始化或刷新指定实例 |

| 项目 | 默认路径 |
| --- | --- |
| 配置 | `~/.nanobot/config.json` |
| 工作区 | `~/.nanobot/workspace/` |

## 状态检查

| 命令 | 作用 |
| --- | --- |
| `nanobot status` | 汇总默认配置和工作区，检查供应商与模型就绪状态 |
| `nanobot status --config <path>` | 检查指定配置 |
| `nanobot status --workspace <path>` | 覆盖工作区进行检查 |

此命令不发送模型请求。成功后运行输出中的 `nanobot agent -m "Hello!"` 验证网络和凭据；失败时按提示打开 **Settings → Models** 或运行 `nanobot onboard --wizard`。

## 终端聊天

| 命令 | 作用 |
| --- | --- |
| `nanobot -m "Hello!"` | 发送一条消息后退出 |
| `nanobot` | 开始交互式终端聊天 |
| `nanobot --session <id>` | 使用 WebSocket 会话键；其他渠道需加 `--classic` |
| `nanobot --workspace <path>` | 覆盖工作区 |
| `nanobot --config <path>` | 指定配置文件 |
| `nanobot --classic` | 使用传统 Python 提示界面，不使用原生终端 UI |
| `nanobot --theme auto|dark|light` | 自动检测终端外观或固定配色 |
| `nanobot --no-markdown` | 使用传统界面，以纯文本输出 |
| `nanobot --logs` | 使用传统界面，同时显示运行日志 |

原生 TUI 中，`/sessions` 切换已保存的对话，`/new-chat` 新建持久对话，`/context` 查看下轮可用的压缩摘要与原始会话末尾。`/branch` 从已完成回复分支，`/diff` 全屏查看最新一轮文件修改。到达顶部后按 `PageUp` 加载更早记录。默认每次启动新建会话，并以启动目录作为工作区；`--session` 选择已有会话，`--workspace` 覆盖启动目录。退出时会打印可直接继续当前会话的 `nanobot agent --session ...` 命令。

### 网关生命周期

原生 TypeScript TUI 与 WebUI 使用同一个本地网关，流式响应、工具进度和 WebSocket 会话共享协议，不另建智能体执行循环。没有网关时，客户端按需启动它。TUI 先绘制界面，再在后台等待网关、获取新凭据并连接。关闭一个 TUI 或 WebUI 启动器只释放该客户端；最后一个交互启动器退出时，按需网关停止。最后一个客户端崩溃后，看门狗也会回收按需网关。

`/detach` 先把共享网关转为持久后台运行，再关闭 TUI，使智能体任务继续。`nanobot gateway --background` 也可启动或提升为这一模式。`nanobot gateway restart` 重启已分离网关且保持其生命周期；附着的前台网关应在所属终端重启。`nanobot gateway stop` 可停止两种模式。

### 外观与键盘操作

默认 `--theme auto` 先使用终端背景绘制，再异步检测实际前景和背景颜色，并跟随支持的实时外观变化。终端或复用器不能可靠报告颜色时，使用 `--theme light` 或 `--theme dark`。点击输入框上方的模型预设与工作区访问标签可打开选择器；方向键、`Enter` 和 `Esc` 提供相同操作。权限变更仍由网关检查本地信任及是否存在执行中的任务。

`Enter` 发送消息。执行过程中，`Enter` 立即发送，`Tab` 等当前回复完成后再发送；macOS 的 `Option+Up` 或 Windows/Linux 的 `Alt+Up` 将最近一条等待消息放回输入框。`Shift+Enter` 换行；终端不能区分组合回车时用 `Ctrl+J`，能区分时也支持 `Alt+Enter` 和 `Ctrl+Enter`。在输入框边缘按 `Up`/`Down` 取回当前已保存会话的输入历史。大段粘贴会折叠为紧凑占位，但原内容不变地发送。

输入 `/` 查找命令和终端导航，输入 `@` 补全已安装应用、配置的 MCP 服务器和已保存会话。方向键选择，`Tab` 补全。`/sessions` 可搜索会话，`/new-chat` 保留当前对话后新建，`/branch` 从已完成回复分支。`/diff` 显示最新一轮只读差异，`Left`/`Right` 切换修改，`Esc` 关闭。`/new` 仍保持跨渠道语义，重置当前聊天。

`Ctrl+C` 根据状态复制选区、停止执行、清空非空输入，或在空闲时退出。`PageUp`/`PageDown` 滚动，`Ctrl+Home`/`Ctrl+End` 跳到记录首尾，`Ctrl+O` 展开或折叠长工具记录。离开底部时会显示滚动条和返回底部提示。供应商提供用量时，底栏显示 token 与缓存用量。终端支持 OSC 52 时可复制选区；调整窗口大小会重排记录，退出会恢复原屏幕。

### 平台支持

平台 wheel 自带匹配的原生终端程序：macOS 13+（Apple Silicon、Intel）、glibc 2.17+ Linux（x64、ARM64）和 Windows x64。x64 运行时要求 SSE4.2。许可证、第三方声明、源码提供、重新链接说明和对应 TUI 源码一同安装在 `nanobot/tui/bin/`。使用这类包不需从 GitHub 下载终端程序，也不要求 Bun。

源码分发包不含原生程序；支持的平台上，启动器可以获取版本匹配的 GitHub 发布归档。`NANOBOT_TUI_NO_DOWNLOAD=1` 禁用的是下载后备路径，不是已经随包安装的 TUI。明确使用 `--classic` 才选择 Python 提示界面。Windows ARM64 和 musl Linux（如 Alpine）没有受支持的原生 TUI wheel，请使用传统界面或 WebUI；Windows ARM64 的 Bun 不支持 OpenTUI 所需 FFI。本地可编辑源码安装需要 Bun，并在原检出仍可用时运行自己的 `tui/` 源码，不会静默改用发行版二进制。

非交互输入输出、`--logs` 和 `--no-markdown` 自动使用传统界面，避免脚本收到终端控制序列或参数被忽略。

输入 `exit`、`quit`、`/exit`、`/quit`、`:q` 或按 `Ctrl+D` 退出。若要关闭 TUI 而保留共享网关及正在执行的任务，使用 `/detach`。恢复的终端会打印停止命令，保留同样的 `--config` 和显式 `--workspace` 选择器。

## 会话存储

会话位于工作区之外的 `<config-dir>/sessions/<workspace-id>/sessions.sqlite3`。已有 JSONL 对话在首次启动时导入。当前迁移策略在 0.4.x 保留导入，并在 **0.5.0** 移除；只有 JSONL 数据的安装必须先经过支持导入的发行版。内部使用的 0.3.6 开发标签不是单独发布的过渡版本。切换前检查最终发行说明及[升级指南](../advanced/updating.md)。

导入成功后，原 `<workspace>/sessions/` 中的 JSONL 及检查点移到 `<config-dir>/sessions/<workspace-id>/jsonl-backup/`，内容保留在智能体工作区之外。已经位于私有会话目录的 JSONL 留在原处。中断后，下次启动会先继续迁移，再提供会话服务；导入失败不会修改源文件。

WebUI 历史也保存在同一会话数据库。网关自动导入旧 `<config-dir>/webui/*.jsonl` 和 `<config-dir>/webui/*.segments/` 中的编号 JSONL。旧记录损坏或无法确定所属对话时，启动报错停止，应先解决提示的问题。

旧 WebUI 历史文件保留为备份。升级后删除的已导入聊天不会在重启时复活。不要删除整个 `webui` 目录，它还保存侧栏偏好和其他 WebUI 状态。

切换版本前，停止共享配置目录的所有 nanobot 实例，同时备份整个配置目录和工作区。运行时只复制 `sessions.sqlite3` 可能漏掉新消息。降级应恢复与旧版兼容的完整升级前备份；旧版不能读取新保存的 WebUI 历史，不要混用当前数据库与旧历史文件。

## WebUI

| 命令 | 作用 |
| --- | --- |
| `nanobot webui` | 准备本地设置并打开浏览器；安装程序管理的环境持久运行，其他安装附着并跟随网关日志 |
| `nanobot webui --detach` | 明确启动或加入持久网关，打开浏览器后返回终端 |
| `nanobot webui --background` | 已弃用，打印等效 `nanobot gateway --background` 命令后退出 |
| `nanobot webui --dev` | 同时启动网关与 Vite，在 `http://127.0.0.1:5173` 提供热更新 |
| `nanobot webui --no-open` | 准备并启动，不打开浏览器 |
| `nanobot webui --no-dock` | 不显示 macOS Dock 图标；分离模式会记住此选择，直到下次启动 WebUI |
| `nanobot webui --port <port>` | 设置 WebUI/WebSocket 端口 |
| `nanobot webui --gateway-port <port>` | 覆盖网关健康检查端口 |
| `nanobot webui --yes` | 不询问，应用安全的本机默认设置；在 **Settings → Models** 配置供应商凭据 |

首次设置默认绑定 `127.0.0.1`。向本机之外开放前，请手动配置并设置 WebUI 密码。

`--dev` 是前台源码工作流，不能与 `--detach` 同用。缺少 `webui/node_modules` 时安装前端依赖，代理到已配置的 WebSocket 端口；启动器退出会停止 Vite，只有没有其他交互客户端持有网关时，共享按需网关才停止。安装程序管理的普通启动和显式 `--detach` 使用持久生命周期，按下面的网关命令管理同一实例。`webui --background` 仅保留迁移提示。

## 网关

`nanobot gateway` 启动已启用的聊天渠道、已配置的 WebUI/WebSocket、定时系统任务、Dream、Heartbeat 和健康检查。本机浏览器用户通常从 `nanobot webui` 开始；服务管理、聊天渠道和高级部署再直接操作网关。默认前台运行，保持原脚本语义；macOS、Linux、Windows 上需要可由 CLI 管理的后台进程时用 `--background`。

| 命令 | 作用 |
| --- | --- |
| `nanobot gateway` | 按默认配置前台启动 |
| `nanobot gateway --verbose` | 显示详细日志 |
| `nanobot gateway --port <port>` | 覆盖健康检查的 `gateway.port` |
| `nanobot gateway --workspace <path>` | 覆盖工作区 |
| `nanobot gateway --config <path>` | 使用指定配置 |
| `nanobot gateway --background` | 启动后台网关 |
| `nanobot gateway status` | 显示 PID、前台/后台模式、显式/按需生命周期、客户端数、状态和日志 |
| `nanobot gateway logs --no-follow` | 输出近期后台日志后退出 |
| `nanobot gateway logs` | 持续查看后台日志 |
| `nanobot gateway restart` | 按当前配置重启记录的后台网关 |
| `nanobot gateway stop` | 停止记录的网关 |
| `nanobot gateway install-service` | 安装 systemd 用户服务或 macOS LaunchAgent |
| `nanobot gateway install-service --dry-run` | 预览服务文件和系统命令 |
| `nanobot gateway uninstall-service` | 移除已安装服务 |

Windows 上，`gateway stop` 等待 `--timeout` 指定秒数（默认 20）以正常停止。需要强制停止时会警告；强制停止可能中断执行中的工作。

自定义实例应在**管理子命令之后**传入相同选择器。把 `--config` 或 `--workspace` 放在管理子命令之前会报用法错误，不会继承：

```bash
nanobot gateway --background --config ./bot-a/config.json --workspace ./bot-a/workspace
nanobot gateway status --config ./bot-a/config.json --workspace ./bot-a/workspace
nanobot gateway stop --config ./bot-a/config.json --workspace ./bot-a/workspace
nanobot gateway install-service --config ./bot-a/config.json --workspace ./bot-a/workspace --name bot-a
```

`--background` 是轻量分离进程。`install-service` 用于登录或启动集成：Linux 使用 systemd 用户服务，macOS 使用 LaunchAgent plist，由操作系统监管前台网关，不在服务内再套后台进程。

默认健康检查地址：

```text
http://127.0.0.1:18790/health
```

内置 WebUI 由 WebSocket 渠道提供，通常是 `8765`，不是健康检查端口。

## 本地触发器

`nanobot trigger` 向聊天中通过 `/trigger <name>` 创建的触发器发送本地消息：

```bash
nanobot trigger trg_8K4P2Q9X "Review PR #4502"
```

保持网关运行，消息才能投递到关联会话。记录为自动化轮次，不会伪装成用户手动输入。

命令先写入工作区持久队列。网关尚未启动时消息会等待；目标会话忙时等待其空闲。网关认领消息后、关联轮次完成前退出，下次启动会重新排队，因此是**至少一次**投递，不保证恰好一次，进程中断后可能重复。智能体已收到而轮次失败时，该次投递标记失败，不会无限重试。每次投递在 `<workspace>/triggers/runs` 留下审计记录。一个工作区只运行一个网关消费者，这不是分布式多消费者队列。

其他本地进程生成消息时可用标准输入：

```bash
generate-report | nanobot trigger trg_8K4P2Q9X
```

| 命令 | 作用 |
| --- | --- |
| `nanobot trigger <id> "message"` | 通过触发器投递消息 |
| `nanobot trigger <id>` | 从标准输入读取 |
| `nanobot trigger --config <path> <id> "message"` | 使用指定配置中的工作区 |
| `nanobot trigger --workspace <path> <id> "message"` | 使用指定工作区 |

触发器在 WebUI 的 Automations 中管理，不提供独立 `list`、`revoke`、`delete` CLI 子命令。可暂停/恢复、重命名、删除、搜索和复制命令。

Webhook 等外部系统可运行自己的小服务，先决定应发送什么内容，再调用此 CLI。完整模型、管理与投递行为见[自动化](automations.md)。

## 指定实例的状态

```bash
nanobot status
```

显示配置路径、工作区、当前模型及供应商摘要，不调用模型。

| 命令 | 作用 |
| --- | --- |
| `nanobot status` | 检查默认实例 |
| `nanobot status --config <path>` | 检查指定配置 |
| `nanobot status --config <path> --workspace <path>` | 检查指定配置并覆盖工作区 |

## 聊天渠道

| 命令 | 作用 |
| --- | --- |
| `nanobot channels status` | 显示渠道配置状态 |
| `nanobot channels status --config <path>` | 检查指定配置 |
| `nanobot channels login <channel>` | 对支持的渠道运行交互登录 |
| `nanobot channels login <channel> --force` | 已有凭据时也重新认证 |
| `nanobot channels login <channel> --config <path>` | 指定配置文件 |
| `nanobot plugins list --config <path>` | 查看指定配置的插件和渠道启用状态 |

示例：

```bash
nanobot channels login whatsapp
nanobot channels login weixin
nanobot channels status
```

具体步骤见[聊天应用](../getting-started/chat-apps.md)。

## 可选功能

无需手改 JSON 即可添加或移除内置能力。启用时可能先安装支持包。停用适用于 Telegram、Matrix、Slack 等渠道，只关闭渠道，不删除已保存设置。

`plugins` 名称为兼容保留。这些是运行时支持包，不是 WebUI Apps 中可调用的工具，不能用 `@` 附加到聊天轮次。

| 功能名 | 启用内容 |
| --- | --- |
| `azure` | Azure 托管模型身份支持 |
| `bedrock` | AWS Bedrock 供应商支持 |
| `langfuse` | OpenAI 兼容供应商及 Codex OAuth 的 Langfuse 追踪 |
| `olostep` | Olostep 网页搜索支持 |
| `telegram`、`slack` 等渠道名 | 连接器包和保存的启用状态 |

| 命令 | 作用 |
| --- | --- |
| `nanobot plugins list` | 显示可用渠道与可选能力 |
| `nanobot plugins enable <name>` | 安装缺失支持并启用 |
| `nanobot plugins enable <name> --logs` | 启用时显示安装日志 |
| `nanobot plugins disable <channel>` | 停用渠道，保留设置 |
| `nanobot plugins list --config <path>` | 读取指定配置 |
| `nanobot plugins enable <name> --config <path>` | 更新指定配置 |
| `nanobot plugins disable <channel> --config <path>` | 停用指定配置的渠道 |

标准安装包含文档和 PDF 阅读。`nanobot plugins enable documents` 与 `nanobot plugins enable pdf` 仍接受，但只是兼容旧用法的空操作。

## 供应商 OAuth

| 命令 | 作用 |
| --- | --- |
| `nanobot provider login openai-codex --set-main` | 登录 Codex，选用其当前默认模型 |
| `nanobot provider login xai-grok --set-main` | 登录符合条件的 X Premium / Grok 订阅，选择 Grok 4.6；支持的模型启用托管 X Search |
| `nanobot provider login github-copilot --set-main` | 登录 GitHub Copilot，选用其当前默认模型 |
| `nanobot provider logout openai-codex` | 移除 OpenAI Codex OAuth 状态 |
| `nanobot provider logout xai-grok --config <path>` | 移除指定实例的 xAI OAuth 状态 |
| `nanobot provider logout github-copilot` | 移除 GitHub Copilot OAuth 状态 |

何时需要明确选择供应商和模型，见 [OAuth 供应商](providers-and-models.md#oauth-providers)。

## 建议先做的检查

```bash
nanobot --version
nanobot status
nanobot agent -m "Hello!"
```

失败时，先看[故障排查](../advanced/troubleshooting.md)，再调试 WebUI、聊天渠道、Docker、systemd 或 SDK。
