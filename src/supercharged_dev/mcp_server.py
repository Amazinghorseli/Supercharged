"""Supercharged Dev — MCP Server

11 个工具，覆盖 Superpowers 方法论 + Headroom 压缩：
- 工作流工具：brainstorm, decompose, review, debug, tdd
- 知识工具：get_skill, list_skills, get_preset
- 压缩工具：compress, retrieve, stats
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import CallToolResult, TextContent, Tool

from .config import (
    SKILL_META,
    get_preset,
    list_all_skills,
    load_skill_file,
)
from .tools.compress import compress_content, get_stats, retrieve_original

server = Server("supercharged-dev")
SKILLS_DIR = Path(__file__).parent / "skills"


# ============================================================
# 工作流工具
# ============================================================

async def handle_brainstorm_design(arguments: dict[str, Any]) -> CallToolResult:
    """苏格拉底式设计打磨"""
    topic = arguments.get("topic", "")
    questions = [
        f"你想做的是「{topic}」对吗？",
        "这个功能解决谁的什么问题？",
        "如果不做这个，用户现在怎么绕过去的？",
        "成功的标准是什么？——具体到可以验证",
        "有哪些约束？（时间/技术栈/兼容性/性能）",
        "最坏情况下会失败成什么样？",
    ]
    return CallToolResult(content=[TextContent(
        type="text",
        text=json.dumps({
            "phase": "brainstorming",
            "topic": topic,
            "questions": questions,
            "instruction": "逐一回答以上问题。全部回答后我会提 2-3 种方案。在获得设计批准前不写代码。",
        }, ensure_ascii=False, indent=2),
    )])


async def handle_decompose_task(arguments: dict[str, Any]) -> CallToolResult:
    """将设计分解为可执行子任务"""
    spec = arguments.get("design_spec", "")
    return CallToolResult(content=[TextContent(
        type="text",
        text=json.dumps({
            "phase": "planning",
            "instruction": (
                "将设计分解为 2-5 分钟子任务。每个任务包含：\n"
                "1. 精确文件路径\n2. 完整代码\n3. 验证步骤\n"
                "任务太大→拆。不明确→标出。\n\n---\n" + spec
            ),
        }, ensure_ascii=False, indent=2),
    )])


async def handle_review_code_diff(arguments: dict[str, Any]) -> CallToolResult:
    """按 5 维度审查代码变更"""
    diff = arguments.get("diff_content", "")
    return CallToolResult(content=[TextContent(
        type="text",
        text=json.dumps({
            "review_dimensions": [
                {"name": "Plan Compliance", "severity": "Critical", "check": "是否符合设计？"},
                {"name": "Correctness", "severity": "Critical", "check": "逻辑是否正确？"},
                {"name": "Testing", "severity": "Major", "check": "有无充分测试？"},
                {"name": "Edge Cases", "severity": "Major", "check": "边界情况？"},
                {"name": "Style & Maintainability", "severity": "Minor", "check": "代码是否干净？"},
            ],
            "rules": ["Critical 阻塞进度", "Major 合并前修复", "Minor 可讨论"],
            "diff": diff,
        }, ensure_ascii=False, indent=2),
    )])


async def handle_debug_root_cause(arguments: dict[str, Any]) -> CallToolResult:
    """四阶段系统化调试"""
    error = arguments.get("error_description", "")
    return CallToolResult(content=[TextContent(
        type="text",
        text=json.dumps({
            "principle": "找到根因前禁止修复",
            "phases": [
                {"phase": 1, "name": "根因调查", "actions": ["收集数据", "建立假设", "实验验证"], "gate": "未确认根因→禁入 Phase 2"},
                {"phase": 2, "name": "修复设计", "actions": ["基于根因设计修复", "评估影响", "考虑副作用"]},
                {"phase": 3, "name": "实施修复", "actions": ["先写失败测试", "实施修复", "测试变绿"]},
                {"phase": 4, "name": "验证", "actions": ["确认修复有效", "跑完整测试", "退化→回 Phase 1"]},
            ],
            "error": error,
        }, ensure_ascii=False, indent=2),
    )])


async def handle_generate_test_skeleton(arguments: dict[str, Any]) -> CallToolResult:
    """TDD 测试框架生成"""
    code = arguments.get("code", "")
    lang = arguments.get("language", "python")
    return CallToolResult(content=[TextContent(
        type="text",
        text=json.dumps({
            "principle": "RED → GREEN → REFACTOR",
            "steps": [
                {"step": "RED", "instruction": f"基于代码先写会失败的测试 (lang: {lang})\n```{lang}\n{code}\n```"},
                {"step": "GREEN", "instruction": "写最少生产代码让测试通过"},
                {"step": "REFACTOR", "instruction": "在测试保护下重构"},
            ],
        }, ensure_ascii=False, indent=2),
    )])


# ============================================================
# 知识工具
# ============================================================

async def handle_get_skill(arguments: dict[str, Any]) -> CallToolResult:
    """获取指定 skill 的完整内容"""
    name = arguments.get("skill_name", "")
    meta = SKILL_META.get(name)
    if not meta:
        return CallToolResult(content=[TextContent(type="text", text=json.dumps({"error": f"Skill '{name}' 不存在"}, ensure_ascii=False))])

    content = load_skill_file(name, SKILLS_DIR)
    if content:
        return CallToolResult(content=[TextContent(type="text", text=content)])
    return CallToolResult(content=[TextContent(type="text", text=json.dumps(meta, ensure_ascii=False, indent=2))])


async def handle_list_skills(arguments: dict[str, Any]) -> CallToolResult:
    """列出所有可用 skills"""
    return CallToolResult(content=[TextContent(type="text", text=json.dumps({"skills": list_all_skills()}, ensure_ascii=False, indent=2))])


async def handle_get_preset_info(arguments: dict[str, Any]) -> CallToolResult:
    """获取预设详情"""
    preset = get_preset(arguments.get("preset_name", "default"))
    if not preset:
        return CallToolResult(content=[TextContent(type="text", text=json.dumps({"error": "预设不存在"}, ensure_ascii=False))])
    return CallToolResult(content=[TextContent(type="text", text=json.dumps(preset, ensure_ascii=False, indent=2))])


# ============================================================
# 压缩工具
# ============================================================

async def handle_compress_content(arguments: dict[str, Any]) -> CallToolResult:
    """压缩内容并缓存原文"""
    result = compress_content(arguments.get("content", ""), arguments.get("content_type", "auto"))
    return CallToolResult(content=[TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))])


async def handle_retrieve_original(arguments: dict[str, Any]) -> CallToolResult:
    """从缓存取回原文"""
    result = retrieve_original(arguments.get("cache_key", ""), arguments.get("query"))
    return CallToolResult(content=[TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))])


async def handle_compression_stats(arguments: dict[str, Any]) -> CallToolResult:
    """会话压缩统计"""
    return CallToolResult(content=[TextContent(type="text", text=json.dumps(get_stats(), ensure_ascii=False, indent=2))])


# ============================================================
# 注册
# ============================================================

TOOL_HANDLERS = {
    "brainstorm_design": handle_brainstorm_design,
    "decompose_task": handle_decompose_task,
    "review_code_diff": handle_review_code_diff,
    "debug_root_cause": handle_debug_root_cause,
    "generate_test_skeleton": handle_generate_test_skeleton,
    "get_skill": handle_get_skill,
    "list_skills": handle_list_skills,
    "get_preset_info": handle_get_preset_info,
    "compress_content": handle_compress_content,
    "retrieve_original": handle_retrieve_original,
    "compression_stats": handle_compression_stats,
}


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="brainstorm_design",
            description="苏格拉底式设计讨论。在编码前帮你打磨想法，提出澄清问题，生成方案建议。适用于任何创造性工作之前。",
            inputSchema={"type": "object", "properties": {"topic": {"type": "string", "description": "要讨论的功能/话题"}, "context": {"type": "string", "description": "项目上下文（可选）"}}, "required": ["topic"]},
        ),
        Tool(
            name="decompose_task",
            description="将设计文档分解为 2-5 分钟的可执行子任务。每个任务包含文件路径、代码、验证步骤。",
            inputSchema={"type": "object", "properties": {"design_spec": {"type": "string", "description": "设计规格文档"}}, "required": ["design_spec"]},
        ),
        Tool(
            name="review_code_diff",
            description="按 5 维度审查代码变更：Plan Compliance(Critical)、Correctness(Critical)、Testing(Major)、Edge Cases(Major)、Style(Minor)。",
            inputSchema={"type": "object", "properties": {"diff_content": {"type": "string", "description": "git diff 输出"}}, "required": ["diff_content"]},
        ),
        Tool(
            name="debug_root_cause",
            description="四阶段系统化调试：根因调查→修复设计→实施修复→验证。核心原则：找到根因前禁止修复。",
            inputSchema={"type": "object", "properties": {"error_description": {"type": "string", "description": "错误信息/日志/复现步骤"}}, "required": ["error_description"]},
        ),
        Tool(
            name="generate_test_skeleton",
            description="RED→GREEN→REFACTOR TDD 循环。基于代码生成测试框架，先写失败测试，再写最少生产代码。",
            inputSchema={"type": "object", "properties": {"code": {"type": "string", "description": "源代码"}, "language": {"type": "string", "description": "编程语言"}}, "required": ["code"]},
        ),
        Tool(
            name="get_skill",
            description="获取指定 Superpowers skill 的完整 Markdown 内容，可直接注入 AI 指令或供阅读。",
            inputSchema={"type": "object", "properties": {"skill_name": {"type": "string", "description": "skill 名称: brainstorming, test-driven-development 等"}}, "required": ["skill_name"]},
        ),
        Tool(
            name="list_skills",
            description="列出所有可用 Superpowers skills，含名称、触发条件和描述。",
            inputSchema={"type": "object", "properties": {}},
        ),
        Tool(
            name="get_preset_info",
            description="获取预设配置详情（包含的 skills 和压缩设置）。预设: minimal, default, aggressive。",
            inputSchema={"type": "object", "properties": {"preset_name": {"type": "string", "description": "预设名称"}}, "required": ["preset_name"]},
        ),
        Tool(
            name="compress_content",
            description="压缩内容节省 LLM Token（50-92%）。自动检测 JSON/代码/文本，调 Headroom 或降级算法。原文自动缓存。",
            inputSchema={"type": "object", "properties": {"content": {"type": "string", "description": "要压缩的内容"}, "content_type": {"type": "string", "enum": ["auto", "json", "code", "text"], "description": "内容类型"}}, "required": ["content"]},
        ),
        Tool(
            name="retrieve_original",
            description="从本地缓存取回被压缩的原文。使用 compress_content 返回的 cache_key。",
            inputSchema={"type": "object", "properties": {"cache_key": {"type": "string", "description": "compress_content 返回的缓存键"}, "query": {"type": "string", "description": "可选检索查询"}}, "required": ["cache_key"]},
        ),
        Tool(
            name="compression_stats",
            description="查看当前 MCP 会话压缩统计：请求数、Token 节省、缓存命中率、运行时间。",
            inputSchema={"type": "object", "properties": {}},
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict[str, Any]) -> CallToolResult:
    handler = TOOL_HANDLERS.get(name)
    if handler:
        return await handler(arguments)
    return CallToolResult(content=[TextContent(type="text", text=f"Unknown tool: {name}")])


async def main():
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
