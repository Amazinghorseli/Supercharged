# Using Git Worktrees（使用 Git Worktree）

在写代码前自动创建隔离的工作环境：

1. 基于 `main`（或目标分支）创建新的 worktree
2. 在 worktree 中创建新分支
3. 运行项目设置和测试基线
4. 验证基线通过 → 开始开发

好处：不影响当前工作区，可以同时并行多个分支。
