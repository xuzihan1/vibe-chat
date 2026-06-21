# Quality Gates 组件设计

## 定位

- 类型：确定性自动化与 Hook 集合
- 目标：将可程序判断的质量规则变成不可绕过的机械门禁，而不是依赖提示词提醒。

## 触发条件

- 代码或受控配置被修改。
- Agent 请求提交、标记 Goal 完成、停止会话或执行发布。
- 新会话启动或收到用户纠正信号。

## 输入

- 工具事件、修改文件列表、命令退出码。
- 项目声明的验证命令和技术栈配置。
- Goal 状态、Review 状态和发布授权状态。
- Evolution Signal 索引或待处理队列。
- 项目根目录 `prompt.txt` 及本次新建或更新的 Skill 文件集合。

## 输出

- `allow`、`block` 或 `warn` 的确定性结果。
- 阻断原因、失败命令原始输出和解除条件。
- 可审计的 Gate 执行记录。
- 必要时向 Controller 注入下一动作提示。

## 核心职责

1. 修改代码后标记需要独立 Review。
2. 在提交或完成前运行项目声明的最小验证。
3. Review 未通过时阻止完成或发布。
4. 构建、测试、安全或隐私门禁失败时阻断后续动作。
5. 检测用户纠正和待处理 evolution signal，但不自行解释语义。
6. 对不同技术栈使用配置化命令，而不是硬编码单一生态。
7. 对所有新建或更新 Skill 执行 GPT-5.5 Prompt 指南合规检查。

## 非职责

- 不判断复杂需求是否满足。
- 不代替 independent-reviewer 进行语义审查。
- 不自动修复失败。
- 不自动 push、发布或执行不可逆动作，除非用户明确配置授权。

## 初始 Gate 集合

- `change-requires-review`：受控文件变化后要求新 Review。
- `commit-validation`：提交前运行类型检查或项目等价验证。
- `goal-completion`：证据与 Review 状态不完整时阻止完成。
- `release-readiness`：构建、隐私、smoke test 和授权缺一不可。
- `evolution-signal`：捕获纠正事件并交给 evolution-manager。
- `session-evolution-check`：会话开始时提示待处理提案。
- `skill-prompt-guideline`：创建或更新 Skill 时确认已读取当前 `prompt.txt`，并检查 outcome-first、成功标准、验证闭环、检索预算和停止规则。

## 质量标准

- 相同输入始终得到相同结果。
- 每次阻断都说明失败项和解除方式。
- Gate 命令来自项目配置并可单独运行。
- 失败不被静默吞掉，原始退出码和关键输出可追踪。
- Gate 自身失败时默认不伪造通过；根据风险选择阻断或明确降级。
- 不产生重复 Review 或无限触发循环。
- Skill Gate 能区分真正缺失与不适用项；例如不需要检索的 Skill 不强制编造检索预算。

## 红线

- 不把模糊自然语言规则实现成脆弱关键词硬门禁。
- 不在无授权时自动 push 或发布。
- 不允许通过修改状态文件绕过真实验证。
- 不把某一平台命令当作所有项目通用实现。
- 不用关键词数量或固定标题机械判断 Prompt 质量；结构可以变化，但语义要求必须满足。

## 失败与停止条件

- 项目未配置验证命令：阻止正式完成并要求配置最小验证合同。
- Gate 环境缺少依赖：报告基础设施阻塞，不伪装为代码失败。
- Hook 重复触发：使用事件 ID 或状态版本保证幂等。
- `prompt.txt` 缺失或未被读取：阻止 Skill 创建完成；内容不合规时返回具体缺失项。
- 条件满足后立即放行，不继续执行与当前事件无关检查。

## 协作关系

- 上游：所有修改和生命周期事件。
- 下游：main-controller、independent-reviewer、evolution-manager。
- document-contracts 定义 Gate 读取的状态格式。

## 典型场景

- 代码修改后，Agent 尝试结束但没有新 Review，Gate 阻止并返回审查要求。
- 发布请求缺少隐私审计结果，Gate 阻止 Release Builder 继续。
- 新 Skill 沿用 4.0 的逐步操作手册且缺少停止条件，Gate 阻止注册并返回 Prompt 合规问题。

## 从 4.0 到 5.0

- 保留 review、commit、stop 和 evolution 门禁的意图。
- 移除自动 push 等高副作用默认行为，并改为跨技术栈可配置合同。
