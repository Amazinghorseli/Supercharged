"""Supercharged Dev — CLI 入口"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from . import __version__
from .config import (
    SKILL_META,
    get_preset,
    list_all_skills,
    list_presets,
)

app = typer.Typer(
    name="supercharged",
    help="Superpowers × Headroom — 让 AI 编程更聪明更省钱",
    add_completion=False,
)
console = Console()

# 子命令组
mcp_app = typer.Typer(help="MCP Server 管理")
skills_app = typer.Typer(help="Skill 管理")
config_app = typer.Typer(help="配置管理")
compress_app = typer.Typer(help="压缩工具")

app.add_typer(mcp_app, name="mcp")
app.add_typer(skills_app, name="skills")
app.add_typer(config_app, name="config")
app.add_typer(compress_app, name="compress")


# ============================================================
# 主命令
# ============================================================

@app.command()
def version():
    """显示版本信息"""
    console.print(f"[bold green]supercharged-dev[/] v{__version__}")
    console.print("Superpowers 方法论 × Headroom 压缩引擎")


@app.command()
def init(
    preset: str = typer.Option("default", "--preset", "-p", help="预设名称: minimal | default | aggressive"),
    dry_run: bool = typer.Option(False, "--dry-run", help="预览模式，不实际修改"),
):
    """一键初始化：安装 skills + 配置 Claude Code"""
    preset_config = get_preset(preset)
    if not preset_config:
        console.print(f"[red]未知预设: {preset}[/]")
        console.print(f"可用预设: {', '.join(list_presets())}")
        raise typer.Exit(1)

    console.print(Panel.fit(
        f"[bold]Supercharged Dev — 初始化[/]\n"
        f"预设: [cyan]{preset}[/]\n"
        f"描述: {preset_config['description']}\n"
        f"Skills: {len(preset_config['skills'])} 个\n"
        f"压缩: {'启用' if preset_config['compress']['enabled'] else '未启用'}",
        title="⚡ 一键初始化"
    ))

    if dry_run:
        console.print("\n[yellow]🔍 预览模式 — 以下是将要执行的操作:[/]")
        console.print(f"  1. 启用 {len(preset_config['skills'])} 个 skills:")
        for s in preset_config["skills"]:
            info = SKILL_META.get(s, {})
            console.print(f"     ✓ [cyan]{s}[/] — {info.get('description', '')}")
        console.print(f"  2. 生成 MCP 配置")
        console.print(f"  3. 写入配置文件")
        if preset_config["compress"]["enabled"]:
            console.print(f"  4. 安装 Headroom 压缩依赖")
        console.print("\n[dim]去掉 --dry-run 即可执行[/]")
        return

    console.print("\n[yellow]🚧 完整实现开发中...[/]")
    console.print("当前阶段：项目骨架搭建完成，init 完整流程在 Phase 4 实现")


# ============================================================
# MCP 子命令
# ============================================================

@mcp_app.command(name="serve")
def mcp_serve():
    """启动 MCP Server（STDIO 模式）"""
    console.print("[bold]启动 Supercharged MCP Server...[/]")
    from .mcp_server import main as mcp_main
    mcp_main()


@mcp_app.command(name="config")
def mcp_config():
    """生成 MCP 配置 JSON"""
    import json
    config = {
        "mcpServers": {
            "supercharged": {
                "command": "uvx",
                "args": ["supercharged-dev", "mcp", "serve"],
            }
        }
    }
    console.print(json.dumps(config, indent=2, ensure_ascii=False))
    console.print("\n[dim]将以上内容添加到 claude_desktop_config.json 的 mcpServers 字段[/]")


@mcp_app.command(name="install")
def mcp_install():
    """安装 MCP Server 到 Claude Desktop"""
    console.print("[yellow]🚧 自动安装功能开发中...[/]")
    console.print("请手动运行 [cyan]supercharged mcp config[/] 查看配置并粘贴到 Claude Desktop 配置文件中")


# ============================================================
# Skills 子命令
# ============================================================

@skills_app.command(name="list")
def skills_list(
    preset_filter: Optional[str] = typer.Option(None, "--preset", "-p", help="按预设过滤"),
):
    """列出所有可用 skills"""
    if preset_filter:
        preset_config = get_preset(preset_filter)
        if not preset_config:
            console.print(f"[red]未知预设: {preset_filter}[/]")
            raise typer.Exit(1)
        skill_names = preset_config["skills"]
        console.print(f"\n预设 [cyan]{preset_filter}[/] 包含的 skills:\n")
    else:
        skill_names = list(SKILL_META.keys())
        console.print("\n全部可用 skills:\n")

    table = Table(title=None, show_header=True, header_style="bold cyan")
    table.add_column("Skill", style="cyan")
    table.add_column("触发时机")
    table.add_column("描述")

    for name in skill_names:
        meta = SKILL_META.get(name, {})
        table.add_row(name, meta.get("trigger", ""), meta.get("description", ""))

    console.print(table)


@skills_app.command(name="show")
def skills_show(
    name: str = typer.Argument(..., help="Skill 名称"),
):
    """查看指定 skill 的完整内容"""
    from .config import load_skill_file

    skills_dir = Path(__file__).parent / "skills"
    content = load_skill_file(name, skills_dir)

    if content:
        console.print(Panel(content, title=f"Skill: {name}"))
    else:
        console.print(f"[red]Skill '{name}' 不存在[/]")


# ============================================================
# Config 子命令
# ============================================================

@config_app.command(name="show")
def config_show():
    """查看当前配置"""
    console.print("[yellow]🚧 配置查看功能开发中...[/]")


@config_app.command(name="preset")
def config_preset(
    name: str = typer.Argument(..., help="预设名称"),
):
    """切换预设"""
    preset_config = get_preset(name)
    if not preset_config:
        console.print(f"[red]未知预设: {name}[/]")
        presets_list = list_presets()
        console.print(f"可用预设: {', '.join(p['name'] for p in presets_list)}")
        raise typer.Exit(1)
    console.print(f"[green]✓[/] 已切换到预设: [cyan]{name}[/]")


# ============================================================
# Compress 子命令
# ============================================================

@compress_app.command(name="test")
def compress_test(
    file: Optional[Path] = typer.Option(None, "--file", "-f", help="要压缩的文件"),
    text: Optional[str] = typer.Option(None, "--text", "-t", help="要压缩的文本"),
):
    """测试压缩效果"""
    if file:
        content = file.read_text(encoding="utf-8")
        console.print(f"文件: {file.name} ({len(content)} 字符)")
    elif text:
        content = text
    else:
        console.print("[red]请指定 --file 或 --text[/]")
        raise typer.Exit(1)

    try:
        from .tools.compress import compress_content
        result = compress_content(content, "auto")
        console.print(Panel.fit(
            f"原始: {result['original_tokens']:,} tokens\n"
            f"压缩后: {result['compressed_tokens']:,} tokens\n"
            f"节省: [green]{result['savings_pct']:.1f}%[/]"
        ))
    except ImportError:
        console.print("[yellow]Headroom 未安装。运行: pip install supercharged-dev[compress][/]")


# ============================================================
# Stats 命令
# ============================================================

@app.command()
def stats():
    """查看 Token 节省统计"""
    console.print("[yellow]🚧 统计功能开发中...[/]")


def main():
    app()


if __name__ == "__main__":
    main()
