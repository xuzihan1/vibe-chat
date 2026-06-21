---
name: quality-gates
description: 将编译、测试、审查、提交、完成、发布、停止和 Skill Prompt 合规等可程序判断规则变成确定性门禁；当代码或受控配置被修改、Agent 请求完成 Goal、提交、停止会话、发布，或新建/更新 Skill 时使用。
---

# Quality Gates

把可机械判断的质量规则变成 `allow`、`warn` 或 `block`。目标是阻止未经验证的完成、提交和发布，而不是替代人类或 Reviewer 做复杂语义判断。

## 开始前

对于需要读取文件或调用工具的 Gate 检查，先发送一至两句简短进度说明，说明要检查的事件、输入和可能阻断点。

读取最小充分输入：修改文件列表、项目验证命令、Goal 状态、Review 状态、发布授权状态、Gate 配置、命令退出码、原始输出和相关状态文档。

## Gate 决策

每个 Gate 输出：

- `allow`：条件满足，可以继续。
- `warn`：存在风险但不阻断；必须说明风险和后续处理。
- `block`：条件不满足；必须说明失败项、原始证据和解除条件。

相同输入必须得到相同结果。Gate 自身失败时不要伪造通过；根据风险阻断或明确降级为 warning。

## 初始 Gate 集合

- `change-requires-review`：受控代码、配置或文档变化后要求新的独立 Review。
- `commit-validation`：提交前运行项目声明的最小验证，如测试、类型检查、lint、构建或等价命令。
- `goal-completion`：Goal 证据、验证命令、Review 状态或阻塞说明不完整时阻止完成。
- `release-readiness`：正式发布前要求构建、隐私/密钥审计、安装态或线上态 smoke test、回退计划和用户授权。
- `evolution-signal`：捕获用户纠正、重复失败和流程缺陷，交给 `evolution-manager`。
- `session-evolution-check`：会话开始时提示待处理治理提案。
- `skill-prompt-guideline`：创建或更新 Skill 时确认读取当前 `prompt.txt`，并检查 outcome-first、成功标准、验证闭环、证据边界、检索预算和停止规则是否适用且完整。

不要用关键词数量或固定标题机械判断 Prompt 质量；结构可以变化，但语义要求必须满足。不需要检索的 Skill 不强制编造检索预算。

## 验证命令

优先使用项目配置中的命令和文档合同：

- package scripts、CI 配置、Makefile、task runner、测试配置和现有文档。
- 变更影响范围小时运行最小相关检查。
- 影响共享行为、发布或基础设施时扩大到构建、回归或 smoke test。
- 缺少最小验证合同时，阻止正式完成并要求配置或说明可接受替代证据。

不要把某一生态命令当作所有项目通用实现。

## 输出

Gate 报告应包含：

```markdown
# Gate Result: <event>

Decision: allow | warn | block

## Checks
- <gate> -> <decision> -> <evidence>

## Blocking Reasons
- <失败项、原始输出摘要、解除条件>

## Next Action
- <交给哪个组件或用户需要做什么>
```

失败时保留关键退出码和原始输出摘要。不要静默吞掉 warning、跳过失败项或通过修改状态文件绕过真实验证。

## 红线

- 不自动 push、发布、删除、重置或执行不可逆动作，除非用户明确配置授权。
- 不代替 `independent-reviewer` 做语义审查。
- 不自动修复失败。
- 不在 Review 或 Release Gate 失败时允许完成或发布。
- 不将模糊自然语言偏好实现成脆弱硬阻断。

## 停止规则

- 当前事件相关 Gate 已给出决策：停止，不继续执行无关检查。
- Gate 环境缺依赖：报告基础设施阻塞和最小解除动作。
- Hook 重复触发：使用事件 ID、文件版本或状态版本保证幂等。
- `prompt.txt` 缺失或未被读取：阻止 Skill 创建完成。
- 条件满足后立即放行；条件失败后给出解除路径并停止。
