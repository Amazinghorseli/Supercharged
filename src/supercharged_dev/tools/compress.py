"""Headroom 压缩集成 + 本地缓存 + 会话统计

可选依赖：headroom-ai。未安装时提供降级压缩。
"""

from __future__ import annotations

import json
import re
import time
from collections import OrderedDict
from dataclasses import dataclass, field
from typing import Any


# ============================================================
# 会话统计
# ============================================================

@dataclass
class SessionStats:
    """当前会话的压缩统计"""
    total_original_tokens: int = 0
    total_compressed_tokens: int = 0
    total_requests: int = 0
    cache_hits: int = 0
    cache_misses: int = 0
    engine: str = "fallback"
    start_time: float = field(default_factory=time.time)

    @property
    def savings_pct(self) -> float:
        if self.total_original_tokens == 0:
            return 0.0
        return (1 - self.total_compressed_tokens / self.total_original_tokens) * 100

    @property
    def elapsed_seconds(self) -> float:
        return time.time() - self.start_time


# 全局会话统计（单例）
_session_stats = SessionStats()

# 简单的内存 LRU 缓存（用于 retrieve）
_cache: OrderedDict[str, str] = OrderedDict()
MAX_CACHE_SIZE = 1000


# ============================================================
# 压缩核心
# ============================================================

def compress_content(content: str, content_type: str = "auto") -> dict[str, Any]:
    """压缩内容，节省 Token 消耗"""
    original_tokens = _estimate_tokens(content)

    # 尝试使用 Headroom
    try:
        from headroom import compress as hr_compress
        result = hr_compress(content, content_type=content_type)
        compressed_tokens = _estimate_tokens(result)
        _update_stats(original_tokens, compressed_tokens, engine="headroom")

        # 缓存原文
        cache_key = _make_cache_key(content)
        _cache_put(cache_key, content)

        return {
            "compressed": result,
            "original_tokens": original_tokens,
            "compressed_tokens": compressed_tokens,
            "savings_pct": _calc_pct(original_tokens, compressed_tokens),
            "engine": "headroom",
            "cache_key": cache_key,
        }
    except ImportError:
        pass

    # 降级压缩
    compressed, _ = _fallback_compress(content, content_type)
    compressed_tokens = _estimate_tokens(compressed)
    _update_stats(original_tokens, compressed_tokens, engine="fallback")

    cache_key = _make_cache_key(content)
    _cache_put(cache_key, content)

    return {
        "compressed": compressed,
        "original_tokens": original_tokens,
        "compressed_tokens": compressed_tokens,
        "savings_pct": _calc_pct(original_tokens, compressed_tokens),
        "engine": "fallback (pip install supercharged-dev[compress] for Headroom)",
        "cache_key": cache_key,
    }


def retrieve_original(cache_key: str, query: str | None = None) -> dict[str, Any]:
    """从缓存取回压缩前的原文"""
    if cache_key in _cache:
        _session_stats.cache_hits += 1
        return {"found": True, "content": _cache[cache_key]}
    else:
        _session_stats.cache_misses += 1
        return {"found": False, "content": None, "hint": "缓存已过期或 key 不存在"}


def get_stats() -> dict[str, Any]:
    """获取当前会话压缩统计"""
    return {
        "total_requests": _session_stats.total_requests,
        "total_original_tokens": _session_stats.total_original_tokens,
        "total_compressed_tokens": _session_stats.total_compressed_tokens,
        "savings_pct": round(_session_stats.savings_pct, 1),
        "cache_hits": _session_stats.cache_hits,
        "cache_misses": _session_stats.cache_misses,
        "cache_size": len(_cache),
        "engine": _session_stats.engine,
        "elapsed_seconds": round(_session_stats.elapsed_seconds, 1),
    }


# ============================================================
# 内部辅助
# ============================================================

def _update_stats(orig: int, comp: int, engine: str = "fallback"):
    _session_stats.total_original_tokens += orig
    _session_stats.total_compressed_tokens += comp
    _session_stats.total_requests += 1
    if engine == "headroom":
        _session_stats.engine = "headroom"


def _make_cache_key(content: str) -> str:
    """基于内容的简单哈希 key"""
    import hashlib
    return hashlib.sha256(content.encode()).hexdigest()[:16]


def _cache_put(key: str, value: str):
    if key in _cache:
        _cache.move_to_end(key)
    _cache[key] = value
    while len(_cache) > MAX_CACHE_SIZE:
        _cache.popitem(last=False)


def _calc_pct(orig: int, comp: int) -> float:
    if orig == 0:
        return 0.0
    return round((1 - comp / orig) * 100, 1)


# ============================================================
# Token 估算与降级压缩
# ============================================================

def _estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)


def _fallback_compress(content: str, content_type: str) -> tuple[str, dict]:
    if content_type == "json" or (content_type == "auto" and _looks_like_json(content)):
        compressed = _compress_json(content)
    elif content_type == "code" or (content_type == "auto" and _looks_like_code(content)):
        compressed = _compress_code(content)
    else:
        compressed = _compress_text(content)

    orig = _estimate_tokens(content)
    comp = _estimate_tokens(compressed)
    savings = _calc_pct(orig, comp)
    return compressed, {"original": orig, "compressed": comp, "savings": savings}


def _looks_like_json(content: str) -> bool:
    s = content.strip()
    return s.startswith("{") or s.startswith("[")


def _looks_like_code(content: str) -> bool:
    indicators = ["def ", "class ", "function ", "import ", "from ", "const ", "let ", "var "]
    return any(i in content[:500] for i in indicators)


def _compress_json(content: str) -> str:
    try:
        data = json.loads(content)
        return json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    except (json.JSONDecodeError, TypeError):
        return re.sub(r'\s+', ' ', content).strip()


def _compress_code(content: str) -> str:
    lines = []
    for line in content.split("\n"):
        s = line.strip()
        if not s:
            continue
        if s.startswith("#") or s.startswith("//"):
            continue
        lines.append(line)
    return "\n".join(lines)


def _compress_text(content: str) -> str:
    paragraphs = content.split("\n\n")
    if len(paragraphs) <= 1:
        return content
    parts = [paragraphs[0]]
    for p in paragraphs[1:]:
        sentences = re.split(r'(?<=[。.!?！？])\s*', p.strip())
        if sentences:
            parts.append(sentences[0])
    return "\n\n".join(parts)
