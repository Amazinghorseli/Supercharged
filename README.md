# ⚡ Supercharged Dev

> **Superpowers 方法论 × Headroom 压缩引擎 — MCP 一键升级你的 AI 编程助手**

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![MCP](https://img.shields.io/badge/MCP-compatible-purple)](https://modelcontextprotocol.io)

---

## 这是什么？

一个 MCP Server，把两套强大的开源工具打包成即插即用的 AI 编程增强包：

| 项目 | 贡献 | 仓库 |
|------|------|------|
| **Superpowers** | 13 个 AI 编程方法论 skill | [obra/superpowers](https://github.com/obra/superpowers) |
| **Headroom** | Token 压缩引擎，节省 60-95% | [chopratejas/headroom](https://github.com/chopratejas/headroom) |

**安装后，任何 MCP 兼容的客户端都能获得：**
- 编码前先设计的 brainstorming 工作流
- RED → GREEN → REFACTOR TDD 铁律
- 系统化调试（找到根因前禁止修复）
- 自动代码审查（5 维度）
- Token 压缩（可选，省钱 60-95%）

---

## 11 个 MCP 工具

### 🧠 工作流工具

| 工具 | 作用 | 适用场景 |
|------|------|---------|
| `brainstorm_design` | 苏格拉底式提问打磨设计 | 任何创造性工作之前 |
| `decompose_task` | 设计 → 2-5 分钟可执行任务 | 设计批准后 |
| `review_code_diff` | 5 维度代码审查 | 任务完成后 |
| `debug_root_cause` | 四阶段系统化调试 | 遇到 bug 时 |
| `generate_test_skeleton` | RED→GREEN→REFACTOR 框架 | 写测试前 |

### 📖 知识工具

| 工具 | 作用 |
|------|------|
| `get_skill` | 获取任意 Superpowers skill 的完整内容 |
| `list_skills` | 列出全部 13 个 skill |
| `get_preset_info` | 查看预设配置详情 |

### 🔧 压缩工具

| 工具 | 作用 | 节省 |
|------|------|------|
| `compress_content` | 压缩内容（Headroom/降级） | 50-92% |
| `retrieve_original` | 从缓存取回原文 | — |
| `compression_stats` | 会话压缩统计 | — |

---

## 快速开始

```bash
# 1. 安装
pip install supercharged-dev

# 2. 启动 MCP Server
supercharged mcp serve

# 3. 在另一个终端用 Claude Desktop 等 MCP 客户端连接
supercharged mcp config  # 查看配置 JSON
```

### Claude Desktop 配置

将以下内容添加到 `claude_desktop_config.json` 的 `mcpServers` 字段：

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

### 安装到项目（文件分发 + 配置）

```bash
cd your-project
supercharged init --preset aggressive
```

这会在 `.claude/skills/` 下写入 13 个 Superpowers skill 文件，并生成 MCP 配置。

---

## Skills 库

| # | Skill | 触发时机 |
|---|-------|----------|
| 1 | brainstorming | 任何创造性工作之前 |
| 2 | writing-plans | 设计批准后 |
| 3 | subagent-driven-development | 执行计划时 |
| 4 | executing-plans | 批量执行任务 |
| 5 | test-driven-development | 写生产代码之前 |
| 6 | systematic-debugging | 遇到 bug 时 |
| 7 | verification-before-completion | 声称修好之前 |
| 8 | requesting-code-review | 任务完成后 |
| 9 | receiving-code-review | 收到审查反馈时 |
| 10 | using-git-worktrees | 写代码前 |
| 11 | finishing-a-development-branch | 所有任务完成后 |
| 12 | dispatching-parallel-agents | 多模块并行时 |
| 13 | writing-skills | 扩展 skill 库时 |

---

## 预设配置

| 预设 | Skills 数 | 压缩 | 适合 |
|------|-----------|------|------|
| `minimal` | 3 | ❌ | 快速开始 |
| `default` | 9 | ❌ | 日常推荐 |
| `aggressive` | 13 | ✅ | 重度用户 |

---

## CLI 命令一览

```bash
supercharged init           # 安装 skills + 配置
supercharged mcp serve      # 启动 MCP Server
supercharged mcp config     # 输出 MCP 配置 JSON
supercharged skills list    # 列出所有 skills
supercharged skills show    # 查看某个 skill 内容
supercharged config preset  # 切换预设
supercharged compress test  # 测试压缩效果
supercharged stats          # 查看压缩统计
```

---

## 安装压缩引擎（可选）

```bash
# 安装 Headroom 获得完整压缩能力
pip install supercharged-dev[compress]
```

### 压缩效果

| 场景 | 节省 |
|------|------|
| JSON MCP 工具输出 | 70-86% |
| 代码搜索结果 | 92% |
| 服务器日志 | 90%+ |
| Agent 会话 | 85% |

---

## 许可证

MIT

## 致谢

- [Superpowers](https://github.com/obra/superpowers) — Jesse Vincent / Prime Radiant
- [Headroom](https://github.com/chopratejas/headroom) — Tejas Chopra
