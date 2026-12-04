# 升级与恢复

信息

0.4.2 已发布，可从 [PyPI](https://pypi.org/project/nanobot-ai/0.4.2/) 和 [GitHub Releases](https://github.com/HKUDS/nanobot/releases/tag/v0.4.2)获取。请沿用原安装方式更新实际运行网关的那套安装。如果使用独立 WebUI 客户端，请将客户端与远程网关更新到同一版本。此版本未启用应用内自动更新。

沿用原来管理 nanobot 的安装方式。当前版本没有 WebUI 更新器时，先通过原安装器或包管理器升级。这不会自动把旧安装变成官方安装器管理的环境。

## 从 0.4.1 升级前

替换现有安装前，请先完成下面与你有关的步骤。

- 如果运行了 `nanobot serve` 或 Compose 的 `nanobot-api` 服务，请在升级前先停止旧服务。独立 `/v1` 服务及其顶层 `api` 配置已移除。Python 集成可改用 [Python SDK](python-sdk.md#botsessions)，它仍能读取旧的 `api:...` 会话。网关、WebUI 和 OpenAI 兼容模型连接不受此项移除影响。Python SDK 不能直接替换 HTTP 接口。

  使用 Compose 时，先用旧 Compose 文件执行 `docker compose stop nanobot-api` 和 `docker compose rm -f nanobot-api`。从新文件删掉服务不会停止仍在运行的容器。请保留数据卷和绑定挂载。要读取旧对话，请用 SDK 打开原配置和工作区，通过 `bot.sessions.list()` 找到旧会话的键，再用 `bot.sessions.get(key)` 读取。
- 如果使用 `agents.defaults.unifiedSession`，请先备份配置和工作区。该设置移除后会被忽略，新消息会进入各自渠道和聊天的会话。升级后请逐个检查聊天，不要预期旧的共享历史会复制到每个聊天中。
- 如果 OpenAI 连接还在使用 `providers.openai.apiType` 或 `api_type`，请在**升级前**用 0.4.1 保存迁移后的 `providers.openai.api` 设置。启动环境中的 `NANOBOT_PROVIDERS__OPENAI__API_TYPE` 或 `NANOBOT_PROVIDERS__OPENAI__APITYPE` 也须单独更新，保存 JSON 不会修改启动环境。

## 从旧 JSONL 安装升级

0.4.x 保留旧模型 JSONL 历史、WebUI JSONL / segments 和各功能代理配置的导入。旧安装可沿用原安装方式直接升级到 0.4.2，无须先安装 0.4.0。这些导入器计划在 0.5.0 移除。

1. 停止所有写入进程，完整备份实例，包括配置目录和工作区。
2. 沿用原安装方式升级，保留 extras、版本约束和安装归属。
3. 使用相同配置和工作区选择参数重新启动。核对原消息和界面历史，检查代理设置，并保存迁移后的共享代理配置。
4. 核对实际运行版本、发送一条新消息，再次重启验证后才算完成。

保留原始备份和 JSONL 导入备份，不要靠覆盖或删除旧数据解决历史缺失。在升级到 0.5.0 之前，先在 0.4.x 完成迁移和验证。仍使用 OpenAI `apiType` / `api_type` 时，请在 0.4.0 或 0.4.1 保存迁移后的 `api` 配置，并在继续升级前替换旧的 API 选择环境变量。

## 从 WebUI 更新

1. 打开侧边栏蓝色更新入口，或 **Settings → About → Update**。打开窗口只检查安装状态，不会安装或重启。
2. 核对准确版本和受影响的网关，等待正在执行的工作结束后再关闭。原本停止的网关不会被这次更新启动。
3. 选择 **Update & restart**。nanobot 下载并验证所需文件、备份受影响的配置实例、安装更新，再重启选定的后台网关，不会重启电脑或浏览器。
4. 等待 **Update complete**，它表示已经重新连接到运行目标版本的网关。选择 **Done** 重新加载界面。隐藏窗口后，可以通过 **Settings → About → View details** 再打开。

应用内更新支持官方安装器新建的环境，以及符合要求、运行后台网关的 POSIX uv 0.11.16 软件源工具安装。其他安装方式会显示对应说明，见[安装归属](#installation-owners)。远程浏览器还需要网关明确允许安装软件包。

本地 macOS 桌面上，后台 WebUI 的 Dock 图标在关闭终端后仍可用，网关停止后才消失。网关重启或恢复并激活后会重新创建图标。替换安装包时图标可能短暂消失，不应用它判断更新进度。`--no-dock` 会记住该实例的选择，见 [Dock 控制](../getting-started/webui.md#macos-dock-icon)。

Stable 和 Preview 的自动安装都要求官方发布批准及通过验证的安装包校验和。验证失败时继续使用当前版本，稍后重试；持续失败则向维护者报告。不要关闭验证，也不要安装错误信息里来历不明的替代文件。验证确认发布经过批准，不保证应用及依赖中的所有代码都无害。

## Stable 与 Preview

**Settings → About → Receive preview updates** 默认关闭。开启后可以较早体验新功能，但出错风险更高。设置影响整个安装，不只影响当前浏览器；修改它需要与安装软件包相同的本地或远程权限。它本身不会下载、安装或重启。

关闭后只接收稳定版更新。如果当前 Preview 比最新稳定版更新，会保留它直到出现更新的稳定版，不会降级或恢复旧数据。Preview 开启时安装正式版，不会取消下一轮开发周期的 Preview 订阅。可以跳过中间预览版本。

功能版本之间也可能发布稳定版修复。Preview 是否可用取决于经过验证的发布，不承诺每天更新。nanobot 之外的包管理器命令不读取这项偏好，需显式选择其版本或渠道。

## 安装归属

不能应用内安装时，更新窗口会识别安装方式并提供对应指引。复制的命令应在**网关所在机器上，以原安装账号**执行。容器部署应操作部署主机，不要把容器内路径当作主机路径。

| 安装方式 | 更新路径 |
| --- | --- |
| 官方安装器新建环境 | 对兼容版本使用 WebUI **Update & restart**；没有归属记录的旧环境不会自动接管 |
| uv 软件源工具 | 使用上方支持的应用内流程，或在原环境执行 `uv tool upgrade nanobot-ai`；保留已有可选依赖、约束和附加包，锁定版本需要明确审查新的约束 |
| pipx | 只有无约束且没有已记录 pip 选项的软件源安装，才直接使用 `pipx upgrade nanobot-ai`；其他情况沿用原要求、软件源、选项、后缀和注入包流程 |
| 普通 pip 虚拟环境 | 使用该环境的 Python 执行 `-m pip install --upgrade 'nanobot-ai[<your existing extras>]'`；基础包省略方括号，不要猜测可选依赖 |
| 源码检出 | 保留本地修改，更新所选版本和环境，遵循[开发说明](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/CONTRIBUTING.md)；源码不等于 Preview 发布渠道 |
| Docker / Compose | 拉取或构建所选镜像，使用现有数据卷重建服务；不要在运行中的容器里用 pip 安装 |
| 系统软件包、服务管理器或 Desktop | 使用分发方或原部署方式提供的更新器和启动器 |

外部更新前停止所有受影响的写入进程，备份配置和数据，再通过原安装方式更新，并用原启动器重启同一批实例。新版本可能迁移存储数据。在 **About** 核对实际运行版本，检查配置和对话是否仍然可用。包管理器成功不等于网关验收完成；手动更新也不会自动获得受管更新器的恢复能力。

不要为绕过错误而更换包管理器。固定 wheel 来源、锁定要求和自定义安装都需要检查原设置。官方新安装失败时，应修复报告的前置条件或网络错误，再运行同一个安装命令。

## 恢复中断的更新

刷新恢复的是保存的进度，**不是安装授权**。已准备的更新可能需要重新审查和确认。断线页面无法判断后台工作进程是否停止，重连期间不要另起一次安装。关闭浏览器不会停止受管更新或恢复过程。

**Check again** 只读取保存状态。**Review update** 要求网关先处理被中断的准备或失败的交接，再打开新的确认界面。仍有执行者活动，或操作已超过可安全丢弃阶段时，会拒绝处理。它不会准备或安装另一项更新；安装仍需要单独确认 **Update & restart**。

请求被拒绝或响应丢失时，保存的任务仍可用于查询和恢复。超时或没有收到响应，不意味着可以创建第二项更新。开始修改安装包后，应使用恢复流程，不要重新安装。

## 自动恢复服务

对于安装器管理的独立环境及支持的后台网关，更新确认也授权对该次操作进行有限恢复。修改安装包前，nanobot 会单独保留原程序和依赖；空间不足则中止安装。

安装失败后，恢复程序会使用已保存文件重试一次已批准目标。如果新网关激活前再次失败，只有在**受保护用户数据没有改变**时，才能恢复原程序并重启已审查的网关。界面显示 **Previous version restored**，不表示更新成功。恢复的服务需要重新审查，才能再次更新。

恢复不会用旧备份覆盖当前配置或对话。用户数据变化、保存文件丢失或损坏、安装归属变化、持续磁盘错误、基础 Python 缺失，或两个恢复进程都丢失，都可能需要人工处理。保留任务和备份，不要删除恢复标记或在其上另行安装。这不保证处理每一种断电故障，也不防御所有恶意代码。其他安装方式仍使用原来的恢复路径。

## 独立恢复

自动恢复不可用或失败时，WebUI 可以显示包含已保存任务 ID、准确 Python 和启动器路径的修复命令。复制后在**网关机器上，以原系统用户**执行。不要求 nanobot 环境还能运行，但需要原来的基础 Python。

以下示例假设网关使用终端通常的主目录，并提供 Python 3.11+ 命令。路径不同时，以 WebUI 给出的完整命令为准。

macOS / Linux：

```sh
python3 -I -S ~/.nanobot/updates/recover.py <job-id>
python3 -I -S ~/.nanobot/updates/recover.py <job-id> --repair
```

Windows PowerShell：

```powershell
python -I -S "$env:USERPROFILE\.nanobot\updates\recover.py" <job-id>
python -I -S "$env:USERPROFILE\.nanobot\updates\recover.py" <job-id> --repair
```

第一条命令只检查任务。`--repair` 显示保存的版本、环境和备份，再要求确认；`--yes` 只有与 `--repair` 同用时才跳过提示。修复复用同一批已验证文件，不下载另一个版本。安装完成但重启失败时，只重试重启，不重装软件包。仅准备过文件，不代表任务已满足修复条件。

恢复验证完成之前，保留原任务目录和备份。文件缺失、变化或环境被另行修改时，需要人工修复。不要用备份覆盖正在运行的数据。降级和恢复用户数据，是各自需要原管理者负责的独立操作。

## 审查一个准确版本

```bash
nanobot update --plan
nanobot update --plan --channel preview
```

这些命令保存一份计划，展示安装方式、已安装和实际运行版本、准确目标、下载信息及预期操作。可能写入计划和元数据缓存，但不会安装、停止任务或重启网关。`--channel` 只用于这次检查，不改变保存的订阅。

计划十五分钟后过期。执行时会重新检查已审查的发布，并拒绝环境变化、发布撤回或构建产物变化。计划不等于安装授权。独立的 `nanobot update`、`--check` 和 `--dev` 命令不会执行保存的计划，见 [CLI 参考](../use-nanobot/cli-reference.md#updating)。

## 修改安装包之前的明确恢复

如果**尚未开始修改安装包**就关闭失败，且应用环境仍完整，可以检查保存的任务，再明确重试已经审查的操作：

```bash
nanobot update --job <plan-id>
nanobot update --job <plan-id> --retry-handoff \
  --previous-confirmation <execution-confirmation-id> --confirm-restart
```

执行第二条命令前，阅读保存事实和原计划。这批准的是关闭、安装和重启，不只是检查连接。同一计划必须仍有效；活动中的执行者会阻止重试。请求被接受不代表操作完成，还需要检查保存结果和运行中的网关。

这些命令不能修复损坏的安装，也不能处理安装包已被中断更新修改的情况。此时使用[独立恢复](#standalone-recovery)。

面向贡献者的 API、归属和执行规则见[更新协议](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/docs/update-protocol.md)。维护者应使用[发布检查表](https://github.com/HKUDS/nanobot/blob/0dc8679edcc6061fbcdf3de13c7e16000e9d1b65/docs/releasing.md)。
