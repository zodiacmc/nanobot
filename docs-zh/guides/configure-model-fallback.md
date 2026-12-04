# 配置模型回退

模型回退会优先尝试主模型，在提供商失败或限流时，按顺序尝试一个或多个备用预设。

## 完成后你会得到什么

- 至少两个 `modelPresets`
- 主模型 `agents.defaults.modelPreset`
- 有序的 `agents.defaults.fallbackModels` 回退链

## 适用场景

需要应对限流、提供商故障、本地模型离线，或希望控制备用模型的成本与速度时，配置回退。

## 开始之前

尚未安装或无法正常回复时，先完成[快速开始](../getting-started/quick-start.md)。已有正常的 WebUI 或 CLI 会话时，继续使用当前实例，不必重新安装或启动第二个 Gateway。

加入回退链前，分别确认每个提供商都能正常工作。

## 最小可用示例

在 **Settings → Models** 创建主模型和备用预设，使用 **Enable preset** 启用并安排顺序。第一个启用的预设是主模型，后面的条目依次作为回退。保存后逐个测试，再正式依赖回退链。

手动配置

将以下结构合并到 `~/.nanobot/config.json`，并替换成自己可用的提供商和模型：

```json
{
  "modelPresets": {
    "Fast": {
      "provider": "primary-provider",
      "model": "primary-model-id",
      "maxTokens": 4096,
      "contextWindowTokens": 65536,
      "temperature": 0.1
    },
    "Deep": {
      "provider": "fallback-provider",
      "model": "fallback-model-id",
      "maxTokens": 4096,
      "contextWindowTokens": 200000,
      "temperature": 0.1
    }
  },
  "agents": {
    "defaults": {
      "modelPreset": "Fast",
      "fallbackModels": ["Deep"]
    }
  }
}
```

`fallbackModels` 中的字符串是预设名称，不是原始模型 ID。将占位模型 ID 换成提供商当前支持的值，常见服务示例见[提供商配置手册](../use-nanobot/provider-cookbook.md)。

## 长期使用建议

- WebUI 中，命名备用预设生成的回复会在时间戳旁显示提供商 Logo 和预设名称。悬停、聚焦或点击标记可查看解释。输入框仍显示所选预设，主模型回复没有回退标记。已保存回复保留当次使用的名称，即使预设后来被重命名或删除也不变。没有记录归属的旧回复，以及未命名的内联回退对象不会显示标记。
- 按实际能力设置上下文窗口；较小的备用窗口会限制可容纳的上下文。
- 允许时，将更快或更便宜的备用模型排在前面。
- 用 `/model <preset>` 在运行时切换，不必编辑配置。
- 预设名称保持清楚易读，WebUI 与 `/model` 都会使用它。

## 安全提醒

- 不同提供商可能使用不同的数据处理政策。
- 不要在共享配置中直接写入密钥。
- 确认备用提供商也可以接收同样的提示词和文件内容。

## 排查问题

- 回退从未触发：确认主模型错误属于可重试或可回退类型。
- 启动失败：检查每个回退字符串是否对应 `modelPresets` 下的键。
- 回退后输出被截断：检查 `maxTokens` 和 `contextWindowTokens`。

## 继续阅读

- [提供商与模型](../use-nanobot/providers-and-models.md)
- [回退预设示例](../use-nanobot/provider-cookbook.md#recipe-fallback-presets)
- [模型回退配置](../use-nanobot/configuration.md#model-fallbacks)
