# 配置 Langfuse 追踪

nanobot 可以通过 Langfuse 的 OpenAI SDK 包装器追踪受支持的 OpenAI 兼容调用，也可以通过 Langfuse 原生 Python SDK 追踪 Codex OAuth 提供商调用。

## 完成后你会得到什么

- 在 nanobot 的同一 Python 环境中安装 Langfuse
- 启动前已设置的 Langfuse 环境变量
- 一次可在 Langfuse 中看到的模型调用

## 适用场景

开发或生产运行中需要观察模型请求、延迟、错误、成本或提示词效果时，使用 Langfuse。

## 安装

尚未安装或无法正常回复时，先完成[快速开始](../getting-started/quick-start.md)，再使用同一个正常工作的实例。

安装 Langfuse：

```bash
nanobot plugins enable langfuse
```

nanobot 使用 Langfuse Python SDK 4.x，最低为 4.7。追踪支持 Langfuse Cloud 和自托管 Langfuse 3.63.0 及以上版本；SDK 会自动在 Langfuse v4 上启用实时摄取。版本关系见 [Langfuse 兼容性说明](https://langfuse.com/docs/compatibility)。

## 最小可用示例

启动 nanobot 前设置凭据：

```bash
export LANGFUSE_SECRET_KEY="sk-lf-..."
export LANGFUSE_PUBLIC_KEY="pk-lf-..."
export LANGFUSE_BASE_URL="https://cloud.langfuse.com"
nanobot agent -m "Hello!"
```

PowerShell：

```powershell
$env:LANGFUSE_SECRET_KEY = "sk-lf-..."
$env:LANGFUSE_PUBLIC_KEY = "pk-lf-..."
$env:LANGFUSE_BASE_URL = "https://cloud.langfuse.com"
nanobot agent -m "Hello!"
```

## 长期使用建议

- Langfuse 使用环境变量配置，不放在 `config.json` 中。
- 启动系统服务时，确保进程也能读取相同变量。
- 先确认提供商可用，再添加追踪；不要把追踪当作首次设置的第一步。
- 除 Codex OAuth 外，不经过 OpenAI 兼容客户端的原生提供商可能不会生成 Langfuse 记录。

## 安全提醒

- Langfuse 项目可能保存敏感提示词和输出，应按敏感数据存储管理。
- 个人、预发布和生产流量使用独立项目。
- 不要将 Langfuse 密钥提交到服务配置文件或代码仓库。

## 排查问题

- 没有追踪记录：确认实际运行的服务进程可以读取环境变量。
- 确认提供商经过 OpenAI 兼容路径，或使用 Codex OAuth。
- 排查系统服务日志前，先在本地完成一次 `nanobot agent -m "Hello!"` 调用。

## 继续阅读

- [Langfuse 配置](../use-nanobot/configuration.md#langfuse-observability)
- [Langfuse 追踪示例](../use-nanobot/provider-cookbook.md#recipe-langfuse-tracing)
- [部署](../advanced/deployment.md)
