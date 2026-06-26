"""Supercharged Dev — CLI 入口

职责分工：
- `supercharged init`    → Skill 文件分发（写到 .claude/skills/）
- `supercharged mcp *`   → MCP Server 管理（纯压缩工具）
- `supercharged skills *`→ 本地 skill 浏览
- `supercharged compress`→ 压缩测试
"""

from __future__ import annotations

import shutil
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
    list_presets,
    load_skill_file,
)

app = typer.Typer(
    name="supercharged",
    help="Superpowers 方法论 × Headroom 压缩 — Skill 分发 + MCP 压缩工具",
    add_completion=False,
)
console = Console()

mcp_app = typer.Typer(help="MCP Server（压缩工具）")
skills_app = typer.Typer(help="Skill 管理")
compress_app = typer.Typer(help="压缩测试")

app.add_typer(mcp_app, name="mcp")
app.add_typer(skills_app, name="skills")
app.add_typer(compress_app, name="compress")


# ============================================================
# 包内 skill 源目录
# ============================================================

def _builtin_skills_dir() -> Path:
    return Path(__file__).parent / "skills"


# ============================================================
# init — 核心命令：分发 skill 文件
# ============================================================

@app.command()
def init(
    preset: str = typer.Option("default", "--preset", "-p", help="预设: minimal | default | aggressive"),
    target: Optional[Path] = typer.Option(
        None, "--target", "-t",
        help="目标项目目录（默认当前目录）",
    ),
    dry_run: bool = typer.Option(False, "--dry-run", help="预览，不实际写入"),
):
    """一键安装：将 Superpowers skill 文件写入项目的 .claude/skills/ 目录"""
    preset_config = get_preset(preset)
    if not preset_config:
        console.print(f"[red]未知预设: {preset}[/]")
        console.print(f"可用: {', '.join(p['name'] for p in list_presets())}")
        raise typer.Exit(1)

    target_dir = Path(target or Path.cwd()).resolve()
    skills_target = target_dir / ".claude" / "skills"
    skill_names = preset_config["skills"]

    # 头信息
    console.print(Panel.fit(
        f"预设: [cyan]{preset}[/] — {preset_config['description']}\n"
        f"Skills: {len(skill_names)} 个\n"
        f"目标: {target_dir}\n"
        f"压缩: {'[green]启用[/]' if preset_config['compress']['enabled'] else '[dim]未启用[/]'}",
        title="⚡ supercharged init"
    ))

    if dry_run:
        console.print("\n[yellow]🔍 预览 — 将写入以下文件:[/]\n")
        for s in skill_names:
            info = SKILL_META.get(s, {})
            console.print(f"  [cyan]{s}.md[/] → {skills_target / f'{s}.md'}")
            console.print(f"    {info.get('description', '')}")

        console.print(f"\n  [dim]mcp_config.json[/] → {target_dir / '.claude' / 'mcp_config.json'}")
        console.print(f"\n[dim]去掉 --dry-run 即可执行[/]")
        return

    # 实际写入
    skills_target.mkdir(parents=True, exist_ok=True)
    source_dir = _builtin_skills_dir()
    written = 0
    skipped = 0

    for s in skill_names:
        src = source_dir / f"{s}.md"
        dst = skills_target / f"{s}.md"
        if src.exists():
            shutil.copy2(src, dst)
            written += 1
            console.print(f"  [green]✓[/] {s}.md")
        else:
            console.print(f"  [yellow]✗[/] {s}.md (源文件缺失)")
            skipped += 1

    # 生成 MCP 配置
    mcp_config = _generate_mcp_config()
    mcp_config_path = target_dir / ".claude" / "mcp_config.json"
    mcp_config_path.parent.mkdir(parents=True, exist_ok=True)
    mcp_config_path.write_text(mcp_config, encoding="utf-8")
    console.print(f"  [green]✓[/] mcp_config.json")

    # 生成 CLAUDE.md 引用（如果不存在则创建）
    claude_md_path = target_dir / "CLAUDE.md"
    _ensure_claude_md(claude_md_path, skill_names)

    # 总结
    console.print(f"\n[bold green]✓ 完成！{written} 个 skill 已写入 {skills_target}[/]")
    console.print(f"\n[dim]下一步:[/]")
    console.print(f"  1. 查看 skills: [cyan]supercharged skills list[/]")
    if preset_config["compress"]["enabled"]:
        console.print(f"  2. 安装压缩依赖: [cyan]pip install supercharged-dev[compress][/]")
    console.print(f"  3. MCP 配置已写入 [cyan]{mcp_config_path}[/]")
    console.print(f"  4. 将 mcp_config.json 的内容合并到 Claude Desktop 的 mcpServers 配置中")


def _generate_mcp_config() -> str:
    import json
    config = {
        "mcpServers": {
            "supercharged": {
                "command": "uvx",
                "args": ["supercharged-dev", "mcp", "serve"],
            }
        }
    }
    return json.dumps(config, indent=2, ensure_ascii=False)


def _ensure_claude_md(path: Path, skill_names: list[str]):
    """如果 CLAUDE.md 不存在则创建，如果存在则在末尾追加 skill 引用"""
    skill_refs = "\n".join(
        f"- 读取 .claude/skills/{s}.md 了解 {SKILL_META.get(s, {}).get('description', s)}"
        for s in skill_names
    )

    if path.exists():
        existing = path.read_text(encoding="utf-8")
        if "supercharged-dev" not in existing:
            new_content = existing.rstrip() + f"\n\n<!-- supercharged-dev skills -->\n{skill_refs}\n"
            path.write_text(new_content, encoding="utf-8")
            console.print(f"  [green]✓[/] 已更新 CLAUDE.md")
    else:
        path.write_text(f"# CLAUDE.md\n\n<!-- supercharged-dev skills -->\n{skill_refs}\n", encoding="utf-8")
        console.print(f"  [green]✓[/] 已创建 CLAUDE.md")


# ============================================================
# version
# ============================================================

@app.command()
def version():
    """显示版本"""
    console.print(f"[bold green]supercharged-dev[/] v{__version__}")


# ============================================================
# MCP 子命令
# ============================================================

@mcp_app.command(name="serve")
def mcp_serve():
    """启动 MCP Server（STDIO 模式）— 仅压缩工具"""
    console.print("[dim]启动 MCP Server (compress / retrieve / stats)...[/]")
    from .mcp_server import main as mcp_main
    mcp_main()


@mcp_app.command(name="config")
def mcp_config():
    """输出 MCP 配置 JSON（用于 Claude Desktop）"""
    console.print(_generate_mcp_config())
    console.print("\n[dim]↑ 复制到 claude_desktop_config.json 的 mcpServers 字段[/]")


# ============================================================
# Skills 子命令
# ============================================================

@skills_app.command(name="list")
def skills_list(
    preset_filter: Optional[str] = typer.Option(None, "--preset", "-p", help="按预设过滤"),
):
    """列出所有可用 skills"""
    if preset_filter:
        cfg = get_preset(preset_filter)
        if not cfg:
            console.print(f"[red]未知预设: {preset_filter}[/]")
            raise typer.Exit(1)
        skill_names = cfg["skills"]
        console.print(f"\n预设 [cyan]{preset_filter}[/] 的 skills:\n")
    else:
        skill_names = list(SKILL_META.keys())
        console.print("\n全部 skills:\n")

    table = Table(header_style="bold cyan")
    table.add_column("Skill", style="cyan")
    table.add_column("触发时机")
    table.add_column("描述")

    for name in skill_names:
        m = SKILL_META.get(name, {})
        table.add_row(name, m.get("trigger", ""), m.get("description", ""))

    console.print(table)


@skills_app.command(name="show")
def skills_show(
    name: str = typer.Argument(..., help="Skill 名称"),
):
    """查看指定 skill 的完整 Markdown 内容"""
    content = load_skill_file(name, _builtin_skills_dir())
    if content:
        console.print(Panel(content, title=f"Skill: {name}"))
    else:
        console.print(f"[red]Skill '{name}' 不存在[/]")


# ============================================================
# Compress 子命令
# ============================================================

@compress_app.command(name="test")
def compress_test(
    file: Optional[Path] = typer.Option(None, "--file", "-f", help="要压缩的文件"),
    text: Optional[str] = typer.Option(None, "--text", "-t", help="要压缩的文本"),
    content_type: str = typer.Option("auto", "--type", help="auto | json | code | text"),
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

    from .tools.compress import compress_content
    result = compress_content(content, content_type)

    console.print(Panel.fit(
        f"引擎: [cyan]{result['engine']}[/]\n"
        f"原始: {result['original_tokens']:,} tokens\n"
        f"压缩后: {result['compressed_tokens']:,} tokens\n"
        f"节省: [green]{result['savings_pct']:.1f}%[/]",
        title="压缩结果"
    ))


# ============================================================
# Stats
# ============================================================

@app.command()
def stats():
    """查看当前 MCP 会话的压缩统计（需先启动 mcp serve）"""
    from .tools.compress import get_stats
    s = get_stats()

    console.print(Panel.fit(
        f"请求数: {s['total_requests']}\n"
        f"原始 Token: {s['total_original_tokens']:,}\n"
        f"压缩后 Token: {s['total_compressed_tokens']:,}\n"
        f"节省: [green]{s['savings_pct']}%[/]\n"
        f"缓存命中: {s['cache_hits']} / 未命中: {s['cache_misses']}\n"
        f"引擎: {s['engine']}\n"
        f"运行时间: {s['elapsed_seconds']}s",
        title="📊 压缩统计"
    ))


def main():
    app()


if __name__ == "__main__":
    main()
