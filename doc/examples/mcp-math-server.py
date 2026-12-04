"""最小 MCP Server 示例：两个算术工具，stdio 传输。

学习用途：对照 nanobot 阶段 3。运行方式有两种：

1. 自测（手动启动，MCP Inspector 或另一个客户端连）：
       .venv\\Scripts\\python.exe doc\\examples\\mcp-math-server.py

2. 注册进 nanobot（合并到 ~/.nanobot/config.json 的 tools.mcpServers）：

   "math": {
     "command": "D:\\my_project\\nanobot\\.venv\\Scripts\\python.exe",
     "args": ["D:\\my_project\\nanobot\\doc\\examples\\mcp-math-server.py"],
     "enabledTools": ["add", "multiply"]
   }

接入后工具名会被包装成 mcp_math_add / mcp_math_multiply。
"""

from __future__ import annotations

from mcp.server.fastmcp import FastMCP

# Server 名字会进入工具名前缀：mcp_<math>_<工具名>
mcp = FastMCP("math")


@mcp.tool()
def add(a: float, b: float) -> str:
    """两个数相加，返回算式与结果。"""
    return f"{a} + {b} = {a + b}"


@mcp.tool()
def multiply(a: float, b: float) -> str:
    """两个数相乘，返回算式与结果。"""
    return f"{a} * {b} = {a * b}"


if __name__ == "__main__":
    # 默认 stdio：由 nanobot 作为子进程拉起，通过标准输入输出讲 JSON-RPC
    mcp.run(transport="stdio")
