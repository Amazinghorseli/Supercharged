"""测试配置管理模块"""

import pytest

from supercharged_dev.config import (
    SKILL_META,
    get_preset,
    get_skill_meta,
    list_all_skills,
    list_presets,
)


def test_list_all_skills():
    skills = list_all_skills()
    assert len(skills) == 13
    assert skills[0]["name"] == "brainstorming"


def test_get_skill_meta():
    meta = get_skill_meta("brainstorming")
    assert meta is not None
    assert "苏格拉底" in meta["description"]

    assert get_skill_meta("nonexistent") is None


def test_get_preset():
    default = get_preset("default")
    assert default is not None
    assert len(default["skills"]) == 9
    assert "brainstorming" in default["skills"]

    aggressive = get_preset("aggressive")
    assert aggressive is not None
    assert len(aggressive["skills"]) == 13
    assert aggressive["compress"]["enabled"] is True

    assert get_preset("nonexistent") is None


def test_list_presets():
    presets = list_presets()
    assert len(presets) == 3

    preset_names = [p["name"] for p in presets]
    assert "minimal" in preset_names
    assert "default" in preset_names
    assert "aggressive" in preset_names
