"""Supercharged Dev — MCP Server

仅暴露有实际计算能力的工具：
- compress_content：压缩内容（调 Headroom 或降级算法）
- retrieve_original：从本地缓存取回原文
- compression_stats：查看会话统计

Skills 分发通过 CLI 的 `supercharged init` 完成，不走 MCP。
"""

from __future__ import annotations

import json
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import CallToolResult, TextContent, Tool

from .tools.compress import compress_content, get_stats, retrieve_original

server = Server("supercharged-dev")


# ============================================================
# 工具处理函数
# ============================================================

async def handle_compress_content(arguments: dict[str, Any]) -> CallToolResult:
    """压缩内容并缓存原文，返回压缩结果"""
    content = arguments.get("content", "")
    content_type = arguments.get("content_type", "auto")

    result = compress_content(content, content_type)

    return CallToolResult(
        content=[TextContent(
            type="text",
            text=json.dumps(result, ensure_ascii=False, indent=2),
        )]
    )


async def handle_retrieve_original(arguments: dict[str, Any]) -> CallToolResult:
    """从缓存取回压缩前的原文"""
    cache_key = arguments.get("cache_key", "")
    query = arguments.get("query")

    result = retrieve_original(cache_key, query)

    return CallToolResult(
        content=[TextContent(
            type="text",
            text=json.dumps(result, ensure_ascii=False, indent=2),
        )]
    )


async def handle_compression_stats(arguments: dict[str, Any]) -> CallToolResult:
    """返回当前会话的压缩统计"""
    stats = get_stats()

    return CallToolResult(
        content=[TextContent(
            type="text",
            text=json.dumps(stats, ensure_ascii=False, indent=2),
        )]
    )


# ============================================================
# 工具注册
# ============================================================

TOOL_HANDLERS = {
    "compress_content": handle_compress_content,
    "retrieve_original": handle_retrieve_original,
    "compression_stats": handle_compression_stats,
}


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="compress_content",
            description=(
                "压缩内容以节省 LLM Token 消耗（节省 50-92%）。"
                "自动检测内容类型（JSON/代码/文本），调用 Headroom 或降级压缩算法。"
                "压缩后的原文自动缓存，可通过 retrieve_original 取回。"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "content": {
                        "type": "string",
                        "description": "要压缩的内容",
                    },
                    "content_type": {
                        "type": "string",
                        "enum": ["auto", "json", "code", "text"],
                        "description": "内容类型，默认 auto 自动检测",
                        "default": "auto",
                    },
                },
                "required": ["content"],
            },
        ),
        Tool(
            name="retrieve_original",
            description=(
                "从本地缓存取回之前被压缩的原文。"
                "compress_content 返回的 cache_key 可用于此工具。"
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "cache_key": {
                        "type": "string",
                        "description": "compress_content 返回的缓存键",
                    },
                    "query": {
                        "type": "string",
                        "description": "可选的查询，用于从原文中检索相关片段",
                    },
                },
                "required": ["cache_key"],
            },
        ),
        Tool(
            name="compression_stats",
            description=(
                "查看当前 MCP 会话的压缩统计：总请求数、原始/压缩 Token 数、"
                "节省比例、缓存命中率、运行时间等。"
            ),
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> CallToolResult:
    handler = TOOL_HANDLERS.get(name)
    if handler:
        return await handler(arguments)
    return CallToolResult(
        content=[TextContent(type="text", text=f"Unknown tool: {name}")]
    )


async def main():
    """启动 MCP Server (STDIO)"""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
