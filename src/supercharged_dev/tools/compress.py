"""Headroom 压缩集成工具

可选依赖：headroom-ai。未安装时提供降级压缩（基于简单规则）。
"""

from __future__ import annotations

import json
import re
from typing import Any


def compress_content(content: str, content_type: str = "auto") -> dict[str, Any]:
    """压缩内容，节省 Token 消耗

    Args:
        content: 要压缩的内容
        content_type: 内容类型 (auto | json | code | text)

    Returns:
        包含压缩结果和统计信息的字典
    """
    # 尝试使用 Headroom
    try:
        from headroom import compress as hr_compress
        result = hr_compress(content, content_type=content_type)
        return {
            "compressed": result,
            "original_tokens": _estimate_tokens(content),
            "compressed_tokens": _estimate_tokens(result),
            "savings_pct": _calc_savings(content, result),
            "engine": "headroom",
        }
    except ImportError:
        pass

    # 降级：基于简单规则的压缩
    compressed, stats = _fallback_compress(content, content_type)
    return {
        "compressed": compressed,
        "original_tokens": stats["original"],
        "compressed_tokens": stats["compressed"],
        "savings_pct": stats["savings"],
        "engine": "fallback (install headroom-ai for better results)",
    }


def _estimate_tokens(text: str) -> int:
    """粗略估算 token 数（4 字符 ≈ 1 token）"""
    return len(text) // 4


def _calc_savings(original: str, compressed: str) -> float:
    """计算节省百分比"""
    orig_tokens = _estimate_tokens(original)
    comp_tokens = _estimate_tokens(compressed)
    if orig_tokens == 0:
        return 0.0
    return (1 - comp_tokens / orig_tokens) * 100


def _fallback_compress(content: str, content_type: str) -> tuple[str, dict]:
    """降级压缩（基于简单规则）"""
    if content_type == "json" or (content_type == "auto" and _looks_like_json(content)):
        compressed = _compress_json(content)
    elif content_type == "code" or (content_type == "auto" and _looks_like_code(content)):
        compressed = _compress_code(content)
    else:
        compressed = _compress_text(content)

    orig = _estimate_tokens(content)
    comp = _estimate_tokens(compressed)
    savings = (1 - comp / orig) * 100 if orig > 0 else 0

    return compressed, {"original": orig, "compressed": comp, "savings": savings}


def _looks_like_json(content: str) -> bool:
    """检测是否为 JSON"""
    stripped = content.strip()
    return stripped.startswith("{") or stripped.startswith("[")


def _looks_like_code(content: str) -> bool:
    """检测是否为代码"""
    code_indicators = ["def ", "class ", "function ", "import ", "from ", "const ", "let ", "var "]
    return any(ind in content[:500] for ind in code_indicators)


def _compress_json(content: str) -> str:
    """压缩 JSON：移除空格、缩短键名"""
    try:
        data = json.loads(content)
        # 返回紧凑格式
        return json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    except json.JSONDecodeError:
        pass

    # 如果解析失败，做简单压缩
    content = re.sub(r'\s+', ' ', content)
    return content.strip()


def _compress_code(content: str) -> str:
    """压缩代码：移除注释、空行、多余空格"""
    lines = content.split("\n")
    result_lines = []

    for line in lines:
        stripped = line.strip()
        # 跳过空行
        if not stripped:
            continue
        # 跳过纯注释行
        if stripped.startswith("#") or stripped.startswith("//"):
            continue
        result_lines.append(line)

    return "\n".join(result_lines)


def _compress_text(content: str) -> str:
    """压缩文本：保留核心句子"""
    # 简单策略：保留首段 + 每段首句
    paragraphs = content.split("\n\n")
    if len(paragraphs) <= 1:
        return content

    compressed_parts = [paragraphs[0]]  # 保留第一段
    for para in paragraphs[1:]:
        sentences = re.split(r'(?<=[。.!?！？])\s*', para.strip())
        if sentences:
            compressed_parts.append(sentences[0])  # 只保留首句

    return "\n\n".join(compressed_parts)
