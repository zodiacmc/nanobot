"""最小 Agent 循环示例：不依赖 nanobot，只靠 OpenAI 兼容 SDK + 工具循环。

学习用途：对照 nanobot 的 AgentRunner（nanobot/agent/runner.py::_run_core）。
核心就一件事：循环调模型 → 有 tool_calls 就执行并回填 → 没有工具调用就输出答案。

运行前设置环境变量（PowerShell）：

    $env:AGENT_API_KEY  = "你的-key"
    $env:AGENT_BASE_URL = "https://api.longcat.chat/openai/v1"   # 任意 OpenAI 兼容端点
    $env:AGENT_MODEL    = "LongCat-2.5"

    .venv\\Scripts\\python.exe doc\\examples\\minimal_agent.py "帮我算 123 乘 456"
"""

from __future__ import annotations

import json
import os
from typing import Any, Callable

from openai import OpenAI

# ── 1. 定义本地可执行工具（等价于 nanobot 里注册进 ToolRegistry 的 Tool） ──


def add(a: float, b: float) -> str:
    return f"{a} + {b} = {a + b}"


def multiply(a: float, b: float) -> str:
    return f"{a} * {b} = {a * b}"


# 工具名 → 本地实现。模型只发工具名和参数，真正执行在这里。
IMPLEMENTATIONS: dict[str, Callable[..., str]] = {
    "add": add,
    "multiply": multiply,
}

# ── 2. 工具的 JSON Schema（发给模型，告诉它有哪些工具、参数怎么填） ──

TOOLS: list[dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "add",
            "description": "两个数相加",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number"},
                    "b": {"type": "number"},
                },
                "required": ["a", "b"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "multiply",
            "description": "两个数相乘",
            "parameters": {
                "type": "object",
                "properties": {
                    "a": {"type": "number"},
                    "b": {"type": "number"},
                },
                "required": ["a", "b"],
            },
        },
    },
]


def run_agent(user_prompt: str, max_iterations: int = 8) -> str:
    client = OpenAI(
        api_key=os.environ["AGENT_API_KEY"],
        base_url=os.environ.get("AGENT_BASE_URL"),
    )
    model = os.environ["AGENT_MODEL"]

    messages: list[dict[str, Any]] = [
        {"role": "user", "content": user_prompt},
    ]

    for iteration in range(max_iterations):
        # 3. 把历史 + 工具定义发给模型
        response = client.chat.completions.create(
            model=model,
            messages=messages,
            tools=TOOLS,
            temperature=0.1,
        )
        message = response.choices[0].message

        # 助手消息回填历史（带 tool_calls 时也要原样保留）
        messages.append(message.model_dump(exclude_none=True))

        # 4. 模型没有要求调用工具 → 最终答案，结束循环
        if not message.tool_calls:
            return message.content or ""

        # 5. 有工具调用：逐个执行，结果以 role=tool 回填
        for tool_call in message.tool_calls:
            name = tool_call.function.name
            raw_args = tool_call.function.arguments
            try:
                args = json.loads(raw_args) if raw_args else {}
            except json.JSONDecodeError:
                args = {}

            implementation = IMPLEMENTATIONS.get(name)
            if implementation is None:
                result = f"Error: 未知工具 {name}"
            else:
                try:
                    result = str(implementation(**args))
                except Exception as exc:  # 工具异常转成错误结果，让模型自己纠正
                    result = f"Error: {exc}"

            print(f"[工具调用] {name}({args}) → {result}")
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": name,
                    "content": result,
                }
            )

    return "达到最大迭代次数，仍未完成。"


if __name__ == "__main__":
    import sys

    prompt = sys.argv[1] if len(sys.argv) > 1 else "帮我算 123 乘 456"
    answer = run_agent(prompt)
    print("\n[最终回复]", answer)
