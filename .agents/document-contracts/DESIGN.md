# Document Contracts 组件设计

## 定位

- 类型：项目事实与接口协议组件
- 目标：规定各组件通过哪些文档交换信息、谁拥有语义、如何验证更新，避免依赖聊天历史传递上下文。

## 触发条件

- 任一组件读取、创建或更新项目事实文档。
- Controller 需要判断项目状态或构造 Sub-Agent 上下文。
- 文档之间出现冲突、漂移或缺失。

## 输入

- 项目中的 Product Spec、Change Log、Design Brief、设计资产、Architecture、ADR、DEV-PLAN、Goal、Review Report 和 Evolution Signal。
- 各组件声明的文档读写需求。
- 项目级 Prompt 规范源 `prompt.txt`。

## 输出

- 每类文档的最低字段、owner、读者和更新规则。
- 文档之间的引用与优先级规则。
- 项目状态判定所需的机器可读状态约定。
- 文档完整性和一致性检查结果。

## 文档清单与所有权

| 文档 | 语义 Owner | 主要消费者 |
|---|---|---|
| `Product-Spec.md` | product-spec-builder | 设计、架构、计划、Goal、Review |
| `Product-Spec-CHANGELOG.md` | product-spec-builder | 计划、架构、Controller |
| `Design-Brief.md` | design-brief-builder | Design Maker、开发、Review |
| 设计文件/清单 | design-maker | 计划、开发、Review |
| `ARCHITECTURE.md` | architecture-builder | 计划、开发、Review |
| `docs/adr/*.md` | architecture-builder | 所有技术组件 |
| `DEV-PLAN.md` | dev-planner | Goal、开发、Review、发布 |
| Goal | goal-creator | 执行者、Reviewer、Gates |
| Review Report | independent-reviewer | Controller、开发、发布 |
| Evolution Signal | evolution-manager | Skill Builder、Controller、Gates |
| `prompt.txt` | 用户 / 项目维护者 | skill-builder、quality-gates、Skill Reviewer |

## 核心职责

1. 定义文档的最低有效结构和稳定标识。
2. 区分事实、决定、假设、状态和证据。
3. 禁止非 owner 静默改写其他组件拥有的语义。
4. 支持局部引用，避免 Goal 或 Agent 包复制全部文档。
5. 维护变更追踪和文档间需求映射。
6. 为 Controller 与 Gates 提供可靠状态，而不是解析自然语言猜测。
7. 将 `prompt.txt` 定义为所有 Skill 创建和更新时的当前 GPT-5.5 Prompt 规范源。

## 非职责

- 不决定具体产品、设计、架构或开发内容。
- 不替代各文档 owner 修改其拥有的语义。
- 不把所有文档强制成同一种模板或粒度。
- 不将聊天历史、临时日志或工具缓存提升为正式事实源。

## 优先级与冲突规则

- Product Spec 管产品行为和范围。
- Design Brief 管设计方向；设计文件管理具体视觉数值。
- Architecture 与 ADR 管技术边界和重要决策理由。
- DEV-PLAN 管工作顺序，不得改变产品事实。
- Goal 管一次执行合同，不覆盖长期文档。
- `prompt.txt` 管 Skill Prompt 编写原则；其最新本地内容优先于旧 Skill 中复制的历史规则。
- 代码展示实际现状，但与事实文档冲突时必须显式处理漂移。

## 更新协议

- 更新必须记录原因、来源、时间和受影响标识。
- 非 owner 发现问题时创建变更请求，不直接重写语义。
- 需求变更先更新 Product Spec，再传播至设计、架构和计划。
- Goal 完成后只更新状态与证据，不把执行细节回灌全部文档。
- Review Report 不可覆盖；重新审查生成新版本。
- 每次创建或更新 Skill 必须重新读取 `prompt.txt`；指南更新后，旧 Skill 不自动视为已迁移，应通过显式审查和变更完成迁移。

## 质量标准

- 每个事实只有一个明确 owner。
- 下游可定位使用的具体需求、决策、Phase 和 Goal。
- 文档变更可追溯到用户决定或验证证据。
- 不依赖聊天记录才能理解当前项目状态。
- 文档不存在未解释的互相冲突。
- 机器状态与人类可读内容保持一致。
- Skill 创建记录能够证明本次使用了哪个版本的 `prompt.txt`。

## 红线

- 不复制同一事实到多个文档并允许独立演化。
- 不让 Goal 成为第二份 Product Spec。
- 不把临时运行日志当作长期架构事实。
- 不由 Gates 或 Reviewer 静默修改需求。
- 不在多个 Skill 中复制并独立维护整份 GPT-5.5 指南。

## 失败与停止条件

- 发现冲突：标记涉及文档和 owner，由 Controller 路由解决。
- 文档缺少稳定标识：先补协议再允许依赖映射。
- Owner 不明确：Controller 必须指定唯一 owner。
- 一致性检查通过后停止，不进行内容层重写。

## 协作关系

- 上游：所有创建或更新项目事实的 Skill、Agent 和用户决定。
- 下游：main-controller、goal-creator、independent-reviewer、quality-gates 及全部文档消费者。
- 本组件维护接口协议；各文档 owner 维护内容语义；Controller 处理跨文档冲突。

## 典型场景

- Product Spec 删除功能后，检查 DEV-PLAN、设计稿和未完成 Goal 是否仍引用它。
- Reviewer 通过 Goal ID 和需求 ID 输出可追踪报告。

## 从 4.0 到 5.0

- 将 4.0 隐含在主控中的文件约定提升为显式组件接口。
- 用文档所有权和引用协议替代跨阶段复制上下文。
