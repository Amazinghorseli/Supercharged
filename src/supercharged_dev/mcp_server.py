"""Supercharged Dev — MCP Server

基于 Anthropic 官方 MCP SDK，暴露 Superpowers 工作流 + Headroom 压缩工具。
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    CallToolResult,
    TextContent,
    Tool,
)

from .config import (
    SKILL_META,
    get_preset,
    list_all_skills,
    list_presets,
    load_skill_file,
)

# ============================================================
# Server 定义
# ============================================================

server = Server("supercharged-dev")

SKILLS_DIR = Path(__file__).parent / "skills"


# ============================================================
# 工具定义
# ============================================================

async def handle_brainstorm_design(arguments: dict[str, Any]) -> CallToolResult:
    """苏格拉底式设计打磨"""
    topic = arguments.get("topic", "")
    context = arguments.get("context", "")

    questions = [
        f"在开始之前，请确认我理解正确：你想要的是「{topic}」对吗？",
        "这个功能解决的是谁的什么问题？",
        "如果这个功能不存在，用户现在是怎么绕过去的？",
        "成功的标准是什么？——具体到可以验证的程度",
        "有哪些约束条件？（时间、技术栈、兼容性、性能）",
        "最坏情况下这个功能会失败成什么样？",
    ]

    result = {
        "phase": "brainstorming",
        "topic": topic,
        "questions": questions,
        "suggestion": (
            "请逐一回答以上问题。全部回答后，我会提出 2-3 种方案并给出推荐。"
            "记住：在获得你的设计批准之前，我不会写任何代码。"
        ),
    }

    return CallToolResult(
        content=[TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]
    )


async def handle_decompose_task(arguments: dict[str, Any]) -> CallToolResult:
    """将设计分解为可执行子任务"""
    design_spec = arguments.get("design_spec", "")

    result = {
        "phase": "planning",
        "instruction": (
            "请根据以下设计规格，将工作分解为 2-5 分钟一个的子任务。\n"
            "每个子任务必须包含：\n"
            "1. 精确的文件路径\n"
            "2. 完整代码（或明确的修改说明）\n"
            "3. 验证步骤（如何确认它工作）\n\n"
            "如果任务太大 → 继续拆\n"
            "如果任务不明确 → 标出需要澄清的地方\n\n"
            f"---\n设计规格:\n{design_spec}"
        ),
    }

    return CallToolResult(
        content=[TextContent(type="text", text=json.dumps(result, ensure_ascii=False, indent=2))]
    )


async def handle_review_code_diff(arguments: dict[str, Any]) -> CallToolResult:
    """按 5 维度审查代码变更"""
    diff_content = arguments.get("diff_content", "")

    review_template = {
        "review_dimensions": [
            {"name": "Plan Compliance", "severity": "Critical", "check": "实现是否符合设计文档？"},
            {"name": "Correctness", "severity": "Critical", "check": "逻辑是否正确？有无明显 bug？"},
            {"name": "Testing", "severity": "Major", "check": "是否有充分的测试覆盖？"},
            {"name": "Edge Cases", "severity": "Major", "check": "是否处理了边界情况？"},
            {"name": "Style & Maintainability", "severity": "Minor", "check": "代码是否干净、可维护？"},
        ],
        "rules": [
            "Critical 问题阻塞进度，必须解决才能继续",
            "Major 问题应该在合并前修复",
            "Minor 问题可以讨论，但默认尊重仓库风格",
        ],
        "diff_to_review": diff_content,
    }

    return CallToolResult(
        content=[TextContent(type="text", text=json.dumps(review_template, ensure_ascii=False, indent=2))]
    )


async def handle_debug_root_cause(arguments: dict[str, Any]) -> CallToolResult:
    """引导四阶段系统化调试"""
    error_description = arguments.get("error_description", "")

    debug_guide = {
        "principle": "在找到根因之前，禁止修复",
        "phases": [
            {
                "phase": 1,
                "name": "根因调查",
                "actions": [
                    "收集所有错误信息、日志、堆栈跟踪",
                    "记录复现步骤（精确到每一步）",
                    "建立 2-3 个假设",
                    "通过实验逐一验证/排除假设",
                ],
                "gate": "未确认根因 → 禁止进入 Phase 2",
            },
            {
                "phase": 2,
                "name": "修复设计",
                "actions": [
                    "基于根因设计修复方案",
                    "评估影响范围（哪些代码路径会受影响）",
                    "考虑副作用",
                ],
            },
            {
                "phase": 3,
                "name": "实施修复",
                "actions": [
                    "先写一个失败的测试来捕捉这个 bug",
                    "实施修复",
                    "观察测试从 RED 变成 GREEN",
                ],
            },
            {
                "phase": 4,
                "name": "验证",
                "actions": [
                    "确认修复有效（用原复现步骤验证）",
                    "运行完整测试套件",
                    "如果还有退化 → 回到 Phase 1",
                ],
            },
        ],
        "error": error_description,
    }

    return CallToolResult(
        content=[TextContent(type="text", text=json.dumps(debug_guide, ensure_ascii=False, indent=2))]
    )


async def handle_generate_test_skeleton(arguments: dict[str, Any]) -> CallToolResult:
    """为给定代码生成 TDD 测试框架"""
    code = arguments.get("code", "")
    language = arguments.get("language", "python")

    tdd_template = {
        "principle": "RED → GREEN → REFACTOR. 没有失败的测试 = 没有生产代码",
        "steps": [
            {
                "step": "RED",
                "instruction": (
                    f"基于以下代码的功能，先写一个会失败的测试。\n"
                    f"语言: {language}\n\n"
                    f"```{language}\n{code}\n```\n\n"
                    f"请生成测试代码，确保它当前会失败（因为功能还没实现/修改）。"
                ),
            },
            {
                "step": "GREEN",
                "instruction": "写最少的生产代码让测试通过。不要多写一行。",
            },
            {
                "step": "REFACTOR",
                "instruction": "在测试的保护下重构代码。消除重复、提升可读性、优化结构。",
            },
        ],
    }

    return CallToolResult(
        content=[TextContent(type="text", text=json.dumps(tdd_template, ensure_ascii=False, indent=2))]
    )


async def handle_get_skill(arguments: dict[str, Any]) -> CallToolResult:
    """获取指定 skill 的完整内容"""
    skill_name = arguments.get("skill_name", "")

    # 先查元数据
    meta = SKILL_META.get(skill_name)
    if not meta:
        return CallToolResult(
            content=[TextContent(
                type="text",
                text=json.dumps({"error": f"Skill '{skill_name}' 不存在"}, ensure_ascii=False),
            )]
        )

    # 加载 skill 文件
    content = load_skill_file(skill_name, SKILLS_DIR)
    if content:
        return CallToolResult(
            content=[TextContent(type="text", text=content)]
        )
    else:
        # 返回元数据作为最小可用信息
        return CallToolResult(
            content=[TextContent(
                type="text",
                text=json.dumps({
                    "name": skill_name,
                    "description": meta["description"],
                    "trigger": meta["trigger"],
                    "note": "Skill 文件尚未创建，以上为元数据摘要",
                }, ensure_ascii=False, indent=2),
            )]
        )


async def handle_list_skills(arguments: dict[str, Any]) -> CallToolResult:
    """列出所有可用 skills"""
    skills = list_all_skills()
    return CallToolResult(
        content=[TextContent(
            type="text",
            text=json.dumps({"skills": skills}, ensure_ascii=False, indent=2),
        )]
    )


async def handle_get_preset_info(arguments: dict[str, Any]) -> CallToolResult:
    """获取预设配置详情"""
    preset_name = arguments.get("preset_name", "default")
    preset = get_preset(preset_name)

    if not preset:
        return CallToolResult(
            content=[TextContent(
                type="text",
                text=json.dumps({"error": f"预设 '{preset_name}' 不存在"}, ensure_ascii=False),
            )]
        )

    return CallToolResult(
        content=[TextContent(
            type="text",
            text=json.dumps(preset, ensure_ascii=False, indent=2),
        )]
    )


# ============================================================
# 工具注册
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
}


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="brainstorm_design",
            description="启动苏格拉底式设计讨论。在编码前帮你打磨想法，提出澄清问题，生成方案建议。",
            inputSchema={
                "type": "object",
                "properties": {
                    "topic": {"type": "string", "description": "要讨论的功能/话题"},
                    "context": {"type": "string", "description": "项目上下文（可选）"},
                },
                "required": ["topic"],
            },
        ),
        Tool(
            name="decompose_task",
            description="将设计文档分解为 2-5 分钟一个的可执行子任务。每个任务含文件路径、代码、验证步骤。",
            inputSchema={
                "type": "object",
                "properties": {
                    "design_spec": {"type": "string", "description": "设计规格文档内容"},
                },
                "required": ["design_spec"],
            },
        ),
        Tool(
            name="review_code_diff",
            description="按 5 个维度审查代码变更：Plan Compliance, Correctness, Testing, Edge Cases, Style。",
            inputSchema={
                "type": "object",
                "properties": {
                    "diff_content": {"type": "string", "description": "git diff 输出"},
                },
                "required": ["diff_content"],
            },
        ),
        Tool(
            name="debug_root_cause",
            description="引导四阶段系统化调试流程：根因调查 → 修复设计 → 实施修复 → 验证。找到根因前禁止修复。",
            inputSchema={
                "type": "object",
                "properties": {
                    "error_description": {"type": "string", "description": "错误描述、日志、复现步骤"},
                },
                "required": ["error_description"],
            },
        ),
        Tool(
            name="generate_test_skeleton",
            description="基于现有代码生成 TDD 测试框架，遵循 RED → GREEN → REFACTOR 循环。",
            inputSchema={
                "type": "object",
                "properties": {
                    "code": {"type": "string", "description": "源代码"},
                    "language": {"type": "string", "description": "编程语言（默认 python）"},
                },
                "required": ["code"],
            },
        ),
        Tool(
            name="get_skill",
            description="获取指定 Superpowers skill 的完整 Markdown 内容，可直接注入到 AI 指令中。",
            inputSchema={
                "type": "object",
                "properties": {
                    "skill_name": {
                        "type": "string",
                        "description": "Skill 名称，如 brainstorming, test-driven-development",
                    },
                },
                "required": ["skill_name"],
            },
        ),
        Tool(
            name="list_skills",
            description="列出所有可用的 Superpowers skills 及其描述和触发条件。",
            inputSchema={
                "type": "object",
                "properties": {},
            },
        ),
        Tool(
            name="get_preset_info",
            description="获取超级预设的详细信息，包括包含哪些 skills 和压缩配置。",
            inputSchema={
                "type": "object",
                "properties": {
                    "preset_name": {
                        "type": "string",
                        "description": "预设名称: minimal, default, aggressive",
                    },
                },
                "required": ["preset_name"],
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
    """启动 MCP Server"""
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
