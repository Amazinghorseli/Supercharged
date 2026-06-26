# ⚡ Supercharged Dev

> **Superpowers 方法论 × Headroom 压缩引擎 — 让 AI 编程更聪明更省钱**

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://python.org)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![MCP](https://img.shields.io/badge/MCP-compatible-purple)](https://modelcontextprotocol.io)

---

## 架构哲学

```
┌────────────────────────────────────────────┐
│            supercharged-dev                 │
│                                             │
│  CLI (init)           MCP Server            │
│  ─────────            ──────────            │
│  Skill 文件分发        压缩 / 检索 / 统计     │
│  (走文件系统)           (走 STDIO)           │
│                                             │
│  "每个工具做自己        "MCP 只做有实际       │
│   擅长的事"             计算量的事"           │
└────────────────────────────────────────────┘
```

**设计原则**：MCP 工具不是 prompt 模板的包装器。每个 MCP 工具必须执行真实的计算/IO 操作。

---

## 两个组件，各司其职

### 📦 CLI：Skill 文件分发

```bash
# 一键安装：把 Superpowers skill 文件写到项目的 .claude/skills/
supercharged init --preset default

# 完成后，Claude Code 可以直接读取这些 .md 文件
# .claude/skills/brainstorming.md
# .claude/skills/test-driven-development.md
# ...
```

13 个 Superpowers 方法论 skill 以纯 Markdown 文件形式分发，不经过 MCP。AI 直接读文件获取行为指南。

### 🔧 MCP Server：压缩工具（仅 3 个）

| 工具 | 实际做什么 |
|------|-----------|
| `compress_content` | 调 Headroom（或降级算法）压缩内容，节省 50-92% Token |
| `retrieve_original` | 从本地 LRU 缓存取回压缩前的原文 |
| `compression_stats` | 返回实时压缩统计（请求数/节省比例/缓存命中率） |

**不是** prompt 模板，**不是** 固定文本返回。每个工具都执行真实的计算。

---

## 快速开始

```bash
# 1. 安装
pip install supercharged-dev

# 2. 安装 skills 到项目
cd your-project
supercharged init --preset aggressive

# 3. 启动 MCP 压缩服务
supercharged mcp serve
```

### Claude Desktop 配置

```bash
# 生成配置
supercharged mcp config
```

将输出 JSON 添加到 Claude Desktop 的 `mcpServers` 字段即可。

---

## Skills 一览

| # | Skill | 做什么 |
|---|-------|--------|
| 1 | brainstorming | 编码前苏格拉底式设计打磨 |
| 2 | writing-plans | 设计 → 2-5 分钟可执行任务 |
| 3 | subagent-driven-development | 子代理驱动 + 两阶段审查 |
| 4 | executing-plans | 批量执行 + 人工检查点 |
| 5 | test-driven-development | RED → GREEN → REFACTOR |
| 6 | systematic-debugging | 四阶段根因分析 |
| 7 | verification-before-completion | 修好之前先验证 |
| 8 | requesting-code-review | 5 维度代码审查 |
| 9 | receiving-code-review | 正确回应审查反馈 |
| 10 | using-git-worktrees | 隔离工作环境 |
| 11 | finishing-a-development-branch | 合并/PR 决策 |
| 12 | dispatching-parallel-agents | 并行子代理 |
| 13 | writing-skills | 创建新 skill 的最佳实践 |

## 预设配置

| 预设 | Skills | 压缩 | 适合 |
|------|--------|------|------|
| `minimal` | 3 | ❌ | 快速开始 |
| `default` | 9 | ❌ | 推荐 |
| `aggressive` | 13 | ✅ | 重度用户 |

---

## 压缩效果

| 场景 | 节省 |
|------|------|
| 代码搜索（100 条结果） | 92% |
| JSON MCP 工具输出 | 70-86% |
| 服务器日志 | 90%+ |
| Agent 会话（10 次调用） | 85% |

安装 Headroom 获得完整效果：`pip install supercharged-dev[compress]`

---

## 致谢

- [Superpowers](https://github.com/obra/superpowers) — Jesse Vincent / Prime Radiant
- [Headroom](https://github.com/chopratejas/headroom) — Tejas Chopra

## License

MIT
