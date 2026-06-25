"""测试压缩模块"""

from supercharged_dev.tools.compress import (
    _looks_like_json,
    _looks_like_code,
    _fallback_compress,
    _estimate_tokens,
)


def test_estimate_tokens():
    assert _estimate_tokens("hello world") == 2  # 11 chars // 4
    assert _estimate_tokens("") == 0


def test_looks_like_json():
    assert _looks_like_json('{"key": "value"}')
    assert _looks_like_json('[1, 2, 3]')
    assert not _looks_like_json("hello world")
    assert not _looks_like_json("def foo():")


def test_looks_like_code():
    assert _looks_like_code("def foo():\n    pass")
    assert _looks_like_code("import os\nimport sys")
    assert _looks_like_code("class MyClass:")
    assert not _looks_like_code("hello world")


def test_fallback_compress_json():
    content = '{"name": "test", "values": [1, 2, 3]}'
    compressed, stats = _fallback_compress(content, "json")
    assert len(compressed) <= len(content)
    assert stats["savings"] >= 0


def test_fallback_compress_text():
    content = "这是第一段。\n\n这是第二段。有更多内容。\n\n这是第三段。"
    compressed, stats = _fallback_compress(content, "text")
    # 应该保留第一段 + 每段首句
    assert "第一段" in compressed


def test_fallback_compress_code():
    content = "# This is a comment\ndef foo():\n    # another comment\n    pass\n"
    compressed, stats = _fallback_compress(content, "code")
    # 不应该包含注释行
    assert "# This is a comment" not in compressed
    assert "def foo():" in compressed
