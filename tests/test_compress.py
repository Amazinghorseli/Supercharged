"""测试压缩模块"""

from supercharged_dev.tools.compress import (
    _looks_like_json,
    _looks_like_code,
    _fallback_compress,
    _estimate_tokens,
    compress_content,
    retrieve_original,
    get_stats,
)


def test_estimate_tokens():
    assert _estimate_tokens("hello world") == 2  # 11 chars // 4
    assert _estimate_tokens("") == 1  # min 1


def test_looks_like_json():
    assert _looks_like_json('{"key": "value"}')
    assert _looks_like_json('[1, 2, 3]')
    assert not _looks_like_json("hello world")


def test_looks_like_code():
    assert _looks_like_code("def foo():\n    pass")
    assert _looks_like_code("import os")
    assert not _looks_like_code("hello world")


def test_fallback_compress_json():
    content = '{"name": "test", "values": [1, 2, 3]}'
    compressed, stats = _fallback_compress(content, "json")
    assert len(compressed) <= len(content)
    assert stats["savings"] >= 0


def test_fallback_compress_code():
    content = "# comment\ndef foo():\n    # another\n    pass\n"
    compressed, stats = _fallback_compress(content, "code")
    assert "# comment" not in compressed
    assert "def foo():" in compressed


def test_fallback_compress_text():
    content = "第一段。\n\n第二段。更多内容。\n\n第三段。"
    compressed, stats = _fallback_compress(content, "text")
    assert "第一段" in compressed


def test_compress_content_returns_cache_key():
    result = compress_content("hello world", "text")
    assert "compressed" in result
    assert "cache_key" in result
    assert "savings_pct" in result
    assert "engine" in result


def test_retrieve_original():
    result = compress_content("test content for cache", "text")
    cache_key = result["cache_key"]

    found = retrieve_original(cache_key)
    assert found["found"] is True
    assert "test content" in found["content"]

    missing = retrieve_original("nonexistent_key")
    assert missing["found"] is False


def test_get_stats():
    stats = get_stats()
    assert "total_requests" in stats
    assert "savings_pct" in stats
    assert "cache_hits" in stats
    assert "engine" in stats
