# ⚡ Supercharged Dev

> **Superpowers 方法论 × Headroom 压缩引擎 — 一键让 AI 编程更聪明更省钱**

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![MCP](https://img.shields.io/badge/MCP-compatible-purple)](https://modelcontextprotocol.io)

---

## 这是什么？

`supercharged-dev` 是一个 CLI 工具 + MCP Server，把两个优秀的开源项目打包成**一键安装**的开发体验：

| 项目 | 做什么 | 仓库 |
|------|--------|------|
| **Superpowers** | 13 个 AI 编程方法论 skill | [obra/superpowers](https://github.com/obra/superpowers) |
| **Headroom** | Token 压缩引擎（节省 60-95%） | [chopratejas/headroom](https://github.com/chopratejas/headroom) |

**安装后，你的 Claude Code 立即获得：**
- ✅ 编码前先设计的 brainstorming 工作流
- ✅ RED → GREEN → REFACTOR 的 TDD 铁律
- ✅ 系统化调试（找到根因前禁止修复）
- ✅ 自动代码审查（5 维度）
- ✅ 可选：Headroom Token 压缩（省钱 60-95%）

---

## 快速开始

### 安装

```bash
# 基础安装（仅 Superpowers 工作流）
pip install supercharged-dev

# 含压缩能力
pip install supercharged-dev[compress]
```

### 一键初始化

```bash
# 推荐配置（9 个核心 skill）
supercharged init

# 最小配置（3 个核心 skill）
supercharged init --preset minimal

# 激进配置（全部 13 个 skill + 压缩）
supercharged init --preset aggressive
```

### 启动 MCP Server

```bash
# 直接启动
supercharged mcp serve

# 查看 MCP 配置
supercharged mcp config
```

将输出的 JSON 添加到 Claude Desktop 配置文件的 `mcpServers` 字段。

---

## MCP 工具一览

| 工具 | 功能 |
|------|------|
| `brainstorm_design` | 苏格拉底式设计打磨 |
| `decompose_task` | 设计 → 可执行子任务 |
| `review_code_diff` | 5 维度代码审查 |
| `debug_root_cause` | 四阶段系统化调试 |
| `generate_test_skeleton` | TDD 测试框架生成 |
| `get_skill` | 获取 skill 完整内容 |
| `list_skills` | 列出所有 skills |
| `get_preset_info` | 查看预设详情 |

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
| `minimal` | 3 | 关闭 | 快速开始，最小侵入 |
| `default` | 9 | 关闭 | 推荐，覆盖主要流程 |
| `aggressive` | 13 | 启用 | 追求极致效率 |

---

## 架构

```
supercharged-dev CLI
    │
    ├── supercharged init      → 一键安装
    ├── supercharged mcp serve  → MCP Server
    ├── supercharged skills     → Skill 管理
    ├── supercharged config     → 配置管理
    └── supercharged compress   → 压缩工具
```

---

## 贡献

欢迎贡献！请确保：

1. PR 解决的是一个真实问题
2. 新建 skill 使用 `writing-skills` 开发
3. 修改现有 skill 需要 before/after eval 证据
4. 不添加第三方依赖（除了已有的可选依赖）

---

## 致谢

- [Superpowers](https://github.com/obra/superpowers) — Jesse Vincent / Prime Radiant
- [Headroom](https://github.com/chopratejas/headroom) — Tejas Chopra

---

## License

MIT
