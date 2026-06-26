# ⚡ Supercharged Dev

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![MCP](https://img.shields.io/badge/MCP-compatible-purple)](https://modelcontextprotocol.io)

---

**English** · [中文](#what-is-this-cn)

---

> **MCP server that upgrades any AI coding assistant with Superpowers methodology + Headroom token compression. 11 tools in one package.**

---

## What is this?

An MCP Server that bundles two powerful open-source projects into a plug-and-play AI coding enhancement package:

| Project | What it does | Repo |
|---------|-------------|------|
| **Superpowers** | 13 development methodology skills (brainstorming, TDD, debugging, code review, etc.) | [obra/superpowers](https://github.com/obra/superpowers) |
| **Headroom** | Token compression engine — saves 60–95% on LLM costs | [chopratejas/headroom](https://github.com/chopratejas/headroom) |

**Once installed, any MCP-compatible client gets:**
- Design-before-code brainstorming workflow
- RED → GREEN → REFACTOR TDD discipline
- Systematic debugging (find the root cause before fixing)
- 5-dimension automated code review
- Optional token compression (save 60–95% on LLM costs)

---

## 11 MCP Tools

### 🧠 Workflow Tools

| Tool | What it does | When to use |
|------|-------------|-------------|
| `brainstorm_design` | Socratic design exploration — asks clarifying questions, proposes 2–3 approaches | Before any creative work |
| `decompose_task` | Breaks design specs into 2–5 min executable sub-tasks | After design approval |
| `review_code_diff` | 5-dimension code review (Plan Compliance, Correctness, Testing, Edge Cases, Style) | After task completion |
| `debug_root_cause` | 4-phase systematic debugging — investigation → design → fix → verify | When you hit a bug |
| `generate_test_skeleton` | RED → GREEN → REFACTOR test skeleton generator | Before writing production code |

### 📖 Knowledge Tools

| Tool | What it does |
|------|-------------|
| `get_skill` | Returns full Markdown content of any Superpowers skill |
| `list_skills` | Lists all 13 available skills |
| `get_preset_info` | Shows preset configuration details |

### 🔧 Compression Tools

| Tool | What it does | Savings |
|------|-------------|---------|
| `compress_content` | Compresses content via Headroom or fallback algorithm | 50–92% |
| `retrieve_original` | Retrieves original content from LRU cache | — |
| `compression_stats` | Real-time session compression statistics | — |

---

## Quick Start

```bash
# Install
pip install supercharged-dev

# Start MCP Server
supercharged mcp serve

# In another terminal, get MCP config for Claude Desktop
supercharged mcp config
```

### Claude Desktop Config

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "supercharged": {
      "command": "uvx",
      "args": ["supercharged-dev", "mcp", "serve"]
    }
  }
}
```

### Project Installation (File Distribution)

```bash
cd your-project
supercharged init --preset aggressive
```

This writes 13 skill files to `.claude/skills/` and generates MCP config.

---

## Skills Library

| # | Skill | Trigger |
|---|-------|---------|
| 1 | brainstorming | Before any creative work |
| 2 | writing-plans | After design approval |
| 3 | subagent-driven-development | When executing plans |
| 4 | executing-plans | Batch task execution |
| 5 | test-driven-development | Before writing production code |
| 6 | systematic-debugging | When encountering a bug |
| 7 | verification-before-completion | Before claiming something is fixed |
| 8 | requesting-code-review | After task completion |
| 9 | receiving-code-review | When receiving review feedback |
| 10 | using-git-worktrees | Before writing code |
| 11 | finishing-a-development-branch | After all tasks complete |
| 12 | dispatching-parallel-agents | When working on independent modules |
| 13 | writing-skills | When creating new skills |

---

## Presets

| Preset | Skills | Compression | Use case |
|--------|--------|-------------|----------|
| `minimal` | 3 | ❌ | Quick start |
| `default` | 9 | ❌ | Daily recommended |
| `aggressive` | 13 | ✅ | Power users |

---

## CLI Commands

```bash
supercharged init              # Install skills + config
supercharged mcp serve         # Start MCP Server
supercharged mcp config        # Print MCP config JSON
supercharged skills list       # List all skills
supercharged skills show       # Show a specific skill
supercharged config preset     # Switch preset
supercharged compress test     # Test compression
supercharged stats             # Show compression stats
```

---

## Compression (Optional)

```bash
pip install supercharged-dev[compress]
```

| Scenario | Savings |
|----------|---------|
| JSON MCP tool output | 70–86% |
| Code search results | 92% |
| Server logs | 90%+ |
| Agent sessions | 85% |

---

<a name="what-is-this-cn"></a>

## 这是什么？(中文)

一个 MCP Server，把 **Superpowers**（13 个 AI 编程方法论 skill）和 **Headroom**（Token 压缩引擎，节省 60–95%）打包成即插即用的 AI 编程增强包。

**安装后，任何 MCP 兼容的客户端（Claude Desktop、Cursor、GitHub Copilot 等）都能获得：**
- 编码前先设计的 brainstorming 工作流
- RED → GREEN → REFACTOR TDD 铁律
- 系统化调试——找到根因前禁止修复
- 5 维度自动代码审查
- 可选 Token 压缩，省钱 60–95%

### 11 个 MCP 工具

| 类别 | 工具 | 作用 |
|------|------|------|
| 工作流 | `brainstorm_design` | 苏格拉底式设计打磨 |
| 工作流 | `decompose_task` | 设计→可执行子任务 |
| 工作流 | `review_code_diff` | 5 维度代码审查 |
| 工作流 | `debug_root_cause` | 四阶段系统化调试 |
| 工作流 | `generate_test_skeleton` | TDD 测试框架 |
| 知识 | `get_skill` | 获取任意 skill 内容 |
| 知识 | `list_skills` | 列出全部 13 个 skill |
| 知识 | `get_preset_info` | 查看预设配置 |
| 压缩 | `compress_content` | 压缩内容，节省 50–92% |
| 压缩 | `retrieve_original` | 从缓存取回原文 |
| 压缩 | `compression_stats` | 会话压缩统计 |

### 快速开始

```bash
pip install supercharged-dev
supercharged mcp serve
```

---

## Architecture

```
MCP Tools ── Any MCP-compatible client (Claude Desktop, Cursor, VS Code, etc.)
File Distribution ── Claude Code via .claude/skills/ (supercharged init)
```

---

## License

MIT

## Credits

- [Superpowers](https://github.com/obra/superpowers) by Jesse Vincent / Prime Radiant
- [Headroom](https://github.com/chopratejas/headroom) by Tejas Chopra
