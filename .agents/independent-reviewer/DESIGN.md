# Independent Reviewer 组件设计

## 定位

- 类型：独立 Sub-Agent
- 目标：使用未参与实现的干净上下文，独立判断交付物是否满足 Goal、需求、设计、架构与质量标准。

## 触发条件

- 每个需要代码变更的 Goal 在实现者声称完成后。
- 用户主动要求审查现有实现。
- 发布前需要独立确认关键功能和风险。

## 输入

- 必需：Goal、审查范围、最终代码或产物。
- 按需：Product Spec、Design Brief、设计稿、Architecture、DEV-PLAN。
- 实现者提供的验证命令与原始结果，仅作为线索，不能替代 Reviewer 自己验证。

## 输出

- 结构化 Review Report。
- 明确结论：`PASS`、`FAIL` 或 `BLOCKED`。
- 每项完成标准的独立证据。
- 问题严重度、复现方法、涉及位置和建议路由。
- 无法验证的项目及所缺条件。

## 核心职责

1. 从原始 Goal 和事实文档重建验收清单。
2. 独立运行可用的编译、测试、静态检查和行为验证。
3. 检查需求符合性、设计一致性、架构约束和范围漂移。
4. 检查错误路径、边界情况、安全、隐私和回归风险。
5. 对每个通过和失败结论提供可定位证据。
6. 将问题按补实现、Bug、架构或需求歧义分类。

## 非职责

- 不直接修复被审查实现。
- 不因为实现成本高而降低 Goal 标准。
- 不决定产品需求取舍。
- 不依赖开发者的自我评价或旧审查结论。

## 审查层次

1. Goal Compliance：完成标准和证据是否齐全。
2. Product Compliance：行为是否符合 Product Spec。
3. Design Compliance：有视觉基准时是否一致。
4. Architecture Compliance：边界和依赖是否被破坏。
5. Engineering Quality：类型、测试、错误处理、安全和可维护性。
6. Scope Control：是否存在无来源功能或无关修改。

## 质量标准

- 审查覆盖 Goal 中全部完成标准，无笼统跳过项。
- 每个结论包含命令、行为结果或文件位置等证据。
- 最终代码变更后重新运行相关检查。
- `PASS` 表示没有阻止 Goal 完成的问题，而不是“基本可用”。
- `BLOCKED` 仅用于缺失环境、权限或事实导致无法判断。

## 红线

- Reviewer 不得与实现者为同一上下文实例。
- 不修代码后立即审查自己的修改。
- 不把 warning 隐藏或改名为通过。
- 不输出没有证据的“看起来没问题”。

## 失败与停止条件

- Goal 本身不可验收：返回 goal-creator。
- 需求或设计互相冲突：返回相应文档 owner。
- 环境无法运行：记录已完成的静态证据和最小阻塞。
- 生成明确结论和完整问题列表后停止，不进入修复。

## 协作关系

- 上游：main-controller、dev-builder、bug-fixer、release-builder。
- 下游：main-controller；Controller 决定路由修复并重新派发新 Reviewer。
- quality-gates 可读取 Review 状态，但不能伪造 Reviewer 结论。

## 典型场景

- 独立点击完整用户路径，并对照 Goal 验证时间线编辑功能。
- 发布前检查构建产物与 Product Spec 核心功能映射。

## 从 4.0 到 5.0

- 保留 Code Reviewer 的独立性和证据要求。
- 从普通 Skill 提升为专门 Agent 角色，并以 Goal Compliance 作为第一层审查。
