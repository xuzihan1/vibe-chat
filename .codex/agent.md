
  # all_buiding_plan 5.0 组件设计文档

  ## Summary

  在 all_buiding_plan_5.0/ 下为每个组件创建独立目录。本阶段只建立详细设计文档，不编写 SKILL.md、Agent Prompt、Hook 脚本或业务实现。

  ## 目录与组件

  创建 15 个组件目录，每个目录包含统一命名的 DESIGN.md。

  ### 11 个 Skills

  1. product-spec-builder：需求澄清、Product Spec 与需求变更。
  2. design-brief-builder：视觉访谈与设计方向。
  3. design-maker：高保真原型和设计资产。
  4. architecture-builder：模块边界、数据流、接口与 ADR。
  5. dev-planner：可独立验收的 Phase 规划。
  6. goal-creator：生成目标、完成标准和验收证据。
  7. dev-builder：执行 Goal、开发、验证和修正循环。
  8. bug-fixer：复现、根因诊断、修复和回归验证。
  9. release-builder：隐私审计、构建、打包、发布与回退。
  10. skill-builder：创建、验证和迭代项目 Skill。
  11. evolution-manager：收集失败信号，新增、修改、合并或删除规则。

  ### 4 个基础组件

  12. main-controller：项目状态识别、Skill 路由、Goal 调度和结果合并。
  13. independent-reviewer：使用干净上下文进行独立验收，不参与实现。
  14. quality-gates：编译、测试、Review、提交、停止等确定性门禁。
  15. document-contracts：定义组件之间共享文档的结构、所有权和更新规则。

  ## DESIGN.md 统一结构

  每份设计文档详细包含：

  - 组件名称、类型和定位。
  - 要解决的问题。
  - 使用时机和触发条件。
  - 前置条件与依赖。
  - 输入：来源、必需字段、可选字段、有效性要求。
  - 输出：产物、格式、接收组件、完成证据。
  - 核心职责。
  - 明确不负责的内容。
  - 权限与决策边界。
  - 与其他组件的调用关系。
  - 主流程骨架，仅描述阶段和循环，不写具体实现步骤。
  - 质量标准与通过条件。
  - 红线和禁止行为。
  - 异常、缺失输入和失败处理。
  - 幂等、重试与停止条件。
  - 文档读写责任。
  - 用户确认点。
  - 可观测证据和审计信息。
  - 隐私与安全要求。

  - Product Spec 是产品需求事实源。
  - Goal 定义单次执行范围、完成标准、证据和停止条件。
  - Review Report 只能由独立 Reviewer 给出。
  - Evolution Signal 必须绑定一次真实失败或明确反馈。
  - 主 Controller 拥有最终路由和合并权；Sub-Agent 不拥有产品决策权。
  - Quality Gates 只处理可程序判断的条件，不代替 Reviewer 的语义判断。

  ## Verification

  完成后检查：

  - 15 个目录全部存在，且每个目录只有当前阶段需要的 DESIGN.md。
  - 11 个 Skill 名称和职责与确认名单一致。
  - 每份文档均包含输入、输出、职责、非职责、通过标准和失败处理。
  - 组件间输入输出能够首尾衔接，没有无人维护的中间产物。
  - Reviewer 与 Builder 职责隔离。
  - Goal Creator 与 Dev Builder 职责隔离。
  - Evolution Manager 同时支持规则增加、修改、合并和删除。
  - 文档不包含具体 Prompt、脚本代码或过早锁死的工具实现。

  ## Assumptions

  - 目录统一使用小写 kebab-case。
  - 设计文档统一命名为 DESIGN.md。
  - 5.0 采用“11 Skills + 4 基础组件”的完整架构。
  - feedback-writer 与 evolution-engine 合并为 evolution-manager。
  - code-review 不再作为普通 Skill，改为 independent-reviewer 基础组件。

  ## Runtime installation index

  This project has an active all_buiding_plan 5.0 runtime installed from
  `all_buiding_plan_5.0/`.

  - Project rules: `AGENTS.md`
  - Skill source: `.agents/<component>/`
  - Codex skill mirror: `.codex/skills/<component>/`
  - Agent metadata: `.codex/agents/<component>.yaml`
  - Hook contracts: `.codex/hooks/`
  - Goals: `.codex/goals/`
  - Independent reviews: `.codex/reviews/`
  - Quality gates: `.codex/gates/`
  - Evolution signals and proposals: `.codex/evolution/`

  At session start, check for pending files in `.codex/evolution/signals/` and
  `.codex/evolution/proposals/`. Before declaring implementation complete, require
  Goal evidence, a fresh independent review when controlled files changed, and a
  quality-gates allow/warn/block record.
