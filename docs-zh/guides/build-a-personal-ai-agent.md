# 搭建个人 AI 智能体

本指南带你搭建本地运行的个人 AI 智能体，通过终端或浏览器对话，再按需连接聊天应用、记忆、工具和自动化任务。

## 最终结果

- 配置好的 nanobot。
- 一个能够正常回复的模型服务商。
- 一次本地智能体回复。
- 用于后续工作的浏览器 WebUI 会话。

## 适用场景

希望自己掌控智能体，而不只是使用托管聊天界面时，可以从这里开始。需要本地工作区访问、工具调用、会话历史、长期记忆、定时工作或聊天应用投递时，nanobot 都能提供相应入口。

## 安装

按照[快速开始](../getting-started/quick-start.md)，选择适合操作系统的推荐安装方式并配置一个模型。先在 WebUI 发送 `Hello!`，确认模型能正常回复，再继续文件任务。不熟悉终端和配置文件时，请先读[新手设置](../getting-started/start-without-technical-background.md)。

## 第一个可运行任务

继续使用刚才收到回复的 WebUI，并选择支持工具调用的模型。如果实例已停止，用 `nanobot webui` 重新打开。

1. 新建一个空的练习目录，在里面保存纯文本文件 `notes.txt`，写入「项目：Atlas。下次评审：星期二。」请使用示例内容，不要放入私人文件。
2. 新建话题，打开工作区目录选择器，选中练习目录并点击 **Confirm**。保留 **Default Permission**。
3. 发送「读取 notes.txt，告诉我项目名称和下次评审是星期几。不要修改文件。」回复应包含 **Atlas** 和 **星期二**。如果找不到文件，检查当前话题是否选中了练习目录。

目录选择的详细步骤，以及将摘要写入文件的示例，见[第一个文件任务](../getting-started/start-without-technical-background.md#your-first-file-task)。

## 持续使用

- 处理文件时选择项目目录；身份或长期记忆需要分开时，使用[独立实例](../advanced/multiple-instances.md)。
- 用 `modelPresets` 为快速、深度、本地或回退模型设置稳定名称。
- 保持 `nanobot gateway` 运行，以支持 WebUI、聊天应用、自动化和 WebSocket 渠道。
- 需要由其他程序调用智能体时，使用 Python SDK 或 OpenAI 兼容 API。

## 安全提醒

- 不要直接把 API key 写入共享文件，使用环境变量。
- 首次连接聊天应用时优先使用配对。`allowFrom` 用于静态白名单，并应保持最小范围。
- 向其他用户开放文件或 Shell 工具前，先启用工作区限制。
- 可能修改文件的实验应使用独立工作区。

## 排查问题

- `nanobot status` 显示配置路径、工作区路径和活动模型。
- 模型不能回复时，先在 **Settings → Models** 修复连接，再添加聊天应用。
- WebUI 能打开但不回复时，检查网关日志和服务商凭据。

## 相关文档

- [快速开始](../getting-started/quick-start.md)
- [核心概念](../use-nanobot/concepts.md)
- [WebUI](../getting-started/webui.md)
- [配置参考](../use-nanobot/configuration.md)
- [故障排查](../advanced/troubleshooting.md)
