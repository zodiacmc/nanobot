# 迁移旧版 API 客户端

0.4.2 移除了 `nanobot serve` 独立 HTTP API。现有的 OpenAI 兼容**模型连接**不受影响。可以通过 Python SDK 嵌入 nanobot、读取旧 API 会话，但 SDK 不能直接替代 HTTP 接口。

- [从 0.4.1 升级](../advanced/updating.md#before-upgrading-from-041)
- [Python SDK](../advanced/python-sdk.md#botsessions)
- [0.4.1 原版文档](https://nanobot.wiki/cn/docs/0.4.1/guides/openai-compatible-agent-api)
