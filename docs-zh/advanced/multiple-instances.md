# 多实例

为每个实例指定独立的主目录。将 `--home` 放在子命令之前；不指定时，nanobot 使用 `~/.nanobot`。

如果你需要为不同客户、用户或工作与个人用途保留独立配置和长期记忆，可以运行多个实例。在同一实例中新建话题或选择另一个项目文件夹，并不能提供这种分离。

独立的主目录和工作区只能分开应用数据，不构成操作系统级的安全边界。以同一个系统用户运行的进程，仍可能通过不受限制的工具访问彼此的文件。对于互不信任的用户，应使用不同的系统账户，或使用挂载目录和凭据均独立的容器，并为各实例配置[工具限制](../use-nanobot/configuration.md#security)。

## 快速开始

```bash
nanobot --home ~/.nanobot-work onboard
nanobot --home ~/.nanobot-work webui --port 8766 --gateway-port 18791
```

在 **Settings → Models** 中配置该实例的模型，通过侧栏的 **应用 → 聊天平台** 配置聊天应用。初始化会将默认工作区保存为 `~/.nanobot-work/workspace`。如果由部署配置管理 JSON，可参考[配置参考](../use-nanobot/configuration.md)中的折叠示例。

其他命令也要使用同一个主目录：

```bash
nanobot --home ~/.nanobot-work status
nanobot --home ~/.nanobot-work agent
nanobot --home ~/.nanobot-work gateway --port 18791
```

同时运行的实例需要使用不同的网关健康检查端口，以及不同的 WebUI 和聊天渠道端口。`webui --port` 设置 WebUI/WebSocket 端口，`--gateway-port` 设置健康检查端口；对于 `gateway` 命令，`--port` 设置的是健康检查端口。也可以将端口保存在各自的配置中。聊天渠道应使用独立的机器人凭据。

## 路径解析

| 数据 | 位置 |
| --- | --- |
| 配置 | `<home>/config.json`，或显式指定的 `--config` |
| 工作区 | 默认为 `<home>/workspace`；已保存的 `agents.defaults.workspace` 优先；`--workspace` 可覆盖前两者 |
| 会话 | `<config-directory>/sessions/<workspace-id>/` |
| 媒体、日志与运行状态 | 配置文件所在目录下 |
| 记忆、技能与定时任务 | 工作区下 |
| CLI 输入历史 | `<home>/history/cli_history` |

显式指定 `--config` 也会选择运行数据目录。应让每个配置文件位于独立目录，并使用不同工作区来分开记忆、技能和会话。新的主目录会获得自己的配置和默认工作区；但选择不同的 `--home` 不会修改已有配置中保存的路径。用 `nanobot --home ~/.nanobot-work status` 检查该实例实际使用的路径。选择主目录不会移动数据，也不会重写现有配置中的路径。

自定义配置和工作区位置：

```bash
nanobot onboard --config ~/bots/work/config.json --workspace ~/work-agent
nanobot webui --config ~/bots/work/config.json --port 8766 --gateway-port 18791
```

也可以把现有配置复制到新目录，再修改 `agents.defaults.workspace`。模型预设可以复用；需要时，选择不同的 `agents.defaults.modelPreset`。

使用相同配置和显式工作区选择参数的交互式 `agent` 与 `webui` 命令共享一个网关。选择参数不同，会产生独立的运行状态和进程；单次调用和 `--classic` 模式则直接执行。后台网关通过命令行参数接收 `--home`。

## 健康检查

每个网关都在 `gateway.host:gateway.port` 提供 `GET /health`，默认仅绑定 `127.0.0.1`。WebSocket 渠道关闭或正常运行时返回 `200`；已启用但未运行时返回 `503`。JSON 字段为 `status`、`process`、`ready` 和 `websocket`；其他路径返回 `404`。

响应还包含标识当前网关的 `runtime`，以及表示是否因维护而暂停接收新工作的 `maintenance`。健康检查就绪，并不单独证明网关当前接受新工作。

这个检查只证明进程存活和 WebSocket 就绪，不检查其他聊天渠道、MCP 服务器或模型连接。网关管理命令见 [CLI 参考](../use-nanobot/cli-reference.md#gateway)。
