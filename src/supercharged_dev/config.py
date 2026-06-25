"""Supercharged Dev — 配置管理模块"""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import yaml


@dataclass
class SkillConfig:
    """单个 skill 的配置"""
    name: str
    enabled: bool = True
    description: str = ""


@dataclass
class CompressConfig:
    """压缩配置"""
    enabled: bool = False
    mode: str = "auto"  # auto | aggressive | conservative
    cache_backend: str = "memory"  # memory | sqlite


@dataclass
class ProjectConfig:
    """项目完整配置"""
    version: str = "0.1.0"
    preset: str = "default"
    skills: list[SkillConfig] = field(default_factory=list)
    compress: CompressConfig = field(default_factory=CompressConfig)


# ============================================================
# 预设定义
# ============================================================

PRESETS: dict[str, dict] = {
    "minimal": {
        "description": "仅核心 skill，最小侵入",
        "skills": [
            "brainstorming",
            "test-driven-development",
            "requesting-code-review",
        ],
        "compress": {"enabled": False},
    },
    "default": {
        "description": "推荐配置，覆盖主要工作流",
        "skills": [
            "brainstorming",
            "writing-plans",
            "test-driven-development",
            "systematic-debugging",
            "verification-before-completion",
            "requesting-code-review",
            "receiving-code-review",
            "using-git-worktrees",
            "finishing-a-development-branch",
        ],
        "compress": {"enabled": False},
    },
    "aggressive": {
        "description": "全部 skill + 最强压缩",
        "skills": [
            "brainstorming",
            "writing-plans",
            "subagent-driven-development",
            "executing-plans",
            "test-driven-development",
            "systematic-debugging",
            "verification-before-completion",
            "requesting-code-review",
            "receiving-code-review",
            "using-git-worktrees",
            "finishing-a-development-branch",
            "dispatching-parallel-agents",
            "writing-skills",
        ],
        "compress": {"enabled": True, "mode": "aggressive", "cache_backend": "sqlite"},
    },
}

# ============================================================
# Skill 元数据
# ============================================================

SKILL_META: dict[str, dict] = {
    "brainstorming": {
        "description": "苏格拉底式设计打磨，在编码前先思考",
        "trigger": "创建功能、添加组件、修改行为之前",
    },
    "writing-plans": {
        "description": "将设计分解为 2-5 分钟的可执行任务",
        "trigger": "设计批准后自动触发",
    },
    "subagent-driven-development": {
        "description": "子代理驱动开发，快节奏 + 两阶段审查",
        "trigger": "执行计划时",
    },
    "executing-plans": {
        "description": "批量执行模式，含人工检查点",
        "trigger": "需要批量执行任务时",
    },
    "test-driven-development": {
        "description": "RED → GREEN → REFACTOR 循环",
        "trigger": "写任何生产代码之前",
    },
    "systematic-debugging": {
        "description": "四阶段根因分析流程",
        "trigger": "遇到 bug 时",
    },
    "verification-before-completion": {
        "description": "确保修复真正生效",
        "trigger": "声称修好之前",
    },
    "requesting-code-review": {
        "description": "提交前的代码审查清单",
        "trigger": "任务完成后",
    },
    "receiving-code-review": {
        "description": "回应反馈的正确方式",
        "trigger": "收到审查反馈时",
    },
    "using-git-worktrees": {
        "description": "隔离工作环境，并行开发",
        "trigger": "写代码前",
    },
    "finishing-a-development-branch": {
        "description": "合并/PR 决策工作流",
        "trigger": "所有任务完成后",
    },
    "dispatching-parallel-agents": {
        "description": "并发子代理工作流",
        "trigger": "多模块并行开发时",
    },
    "writing-skills": {
        "description": "创建新 skill 的最佳实践",
        "trigger": "需要扩展 skill 库时",
    },
}


def get_preset(preset_name: str) -> Optional[dict]:
    """获取预设配置"""
    return PRESETS.get(preset_name)


def get_skill_meta(skill_name: str) -> Optional[dict]:
    """获取 skill 元数据"""
    return SKILL_META.get(skill_name)


def list_all_skills() -> list[dict]:
    """列出所有可用 skill"""
    return [
        {"name": name, **meta}
        for name, meta in SKILL_META.items()
    ]


def list_presets() -> list[dict]:
    """列出所有预设"""
    return [
        {"name": name, "description": preset["description"], "skill_count": len(preset["skills"])}
        for name, preset in PRESETS.items()
    ]


def load_skill_file(skill_name: str, skills_dir: Path) -> Optional[str]:
    """从文件系统加载 skill 的 Markdown 内容"""
    file_path = skills_dir / f"{skill_name}.md"
    if file_path.exists():
        return file_path.read_text(encoding="utf-8")
    return None


def get_config_path() -> Path:
    """获取用户配置文件路径"""
    import os
    if os.name == "nt":
        base = Path(os.environ.get("APPDATA", Path.home() / "AppData" / "Roaming"))
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    config_dir = base / "supercharged-dev"
    config_dir.mkdir(parents=True, exist_ok=True)
    return config_dir / "config.yaml"
