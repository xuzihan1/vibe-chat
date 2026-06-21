---
name: dev-planner
description: 将稳定的产品、设计和架构要求拆解为依赖有序、风险前置、每阶段可运行且可独立验收的 DEV-PLAN。用户要求制定或更新开发计划、将 Product Spec 转为 Phase、调整未完成开发路线、检查计划覆盖和验收证据，或 main-controller 需要进入开发排期时使用。
---

# Dev Planner

把稳定需求拆成可执行、可验证、可持续更新的 `DEV-PLAN.md`。优先规划阶段目标、依赖、验收证据和风险验证；不要提前锁死 dev-builder 应在执行时探索决定的函数、接口和文件细节。

## 开始前

对于需要读取文件或调用工具的任务，先发送一至两句简短进度说明。

确认输入是否足够：

- 必需：Product Spec 或等价的稳定需求说明。
- 推荐：Architecture、Design Brief、设计稿、现有代码地图、测试能力、部署约束。
- 迭代输入：现有 `DEV-PLAN.md`、需求变更记录、用户验收反馈、已完成 Phase 状态。

只在缺失信息会改变 Phase 顺序、技术路线或验收边界时提问。能从仓库、文档或现有计划发现的事实先自行探索。

## 规划目标

生成或更新 `DEV-PLAN.md`，使 dev-builder 能按 Phase 逐步实现，并且每个 Phase 结束时项目都应可运行、可观察、可验收。

计划必须回答：

- 先做什么、后做什么，以及排序依据。
- 每个 Phase 交付什么用户可见结果或可验证系统能力。
- 每个 Phase 依赖哪些前置条件。
- 验收时需要哪些证据。
- 哪些高风险未知必须提前验证。
- Product Spec 的核心需求分别由哪个 Phase 覆盖。

## 生成模式

当不存在可用 `DEV-PLAN.md`，或用户要求从稳定需求创建开发计划时：

1. 读取 Product Spec，提取产品目标、核心功能、技术方向、数据需求、非功能约束和明确非目标。
2. 按需读取 Architecture、Design Brief、设计稿和现有代码。已有代码时，以实际结构作为约束；没有代码时，只写关键系统区域和合理目录约定。
3. 识别功能依赖和风险依赖。基础设施、数据模型、外部 SDK、运行环境和关键集成应在依赖它们的大规模功能前验证。
4. 将工作拆为垂直 Phase。每个 Phase 通常包含 1-3 个内聚交付物，结束时必须能运行或观察新增结果。
5. 按模板输出 `DEV-PLAN.md`。需要稳定格式时读取 `templates/dev-plan-template.md`。

## 迭代模式

当已有 `DEV-PLAN.md` 且需求、设计、架构或执行反馈发生变化时：

- 先读取现有计划和变更来源，定位受影响需求、Phase、依赖和验收项。
- 默认只更新未完成 Phase。已完成 Phase 保持不变，除非用户明确批准迁移或重做。
- 新功能优先插入最小受影响位置，不为整齐编号重排无关 Phase。
- 技术路线变化可能影响多个 Phase 时，先说明影响范围和需要确认的架构决策。
- 更新后重新检查需求覆盖、依赖顺序和验收证据。

## Phase 设计规则

- **可验证**：每个 Phase 的完成标准必须能通过构建、测试、运行、截图、日志、API 响应或人工验收等证据确认。
- **依赖正序**：被依赖的基础设施、数据结构、路由、权限、外部集成和核心服务先于依赖它们的功能。
- **风险前置**：不确定 SDK、外部接口、性能瓶颈、数据迁移和部署约束应在早期用窄范围验证。
- **垂直切片**：业务 Phase 应交付可感知能力，不创建只堆内部代码且无法演示的阶段。
- **粒度适中**：Phase 过大时按用户旅程、页面、数据边界或集成边界拆分；Phase 过小时合并到相邻内聚目标。
- **实现自由度**：不要预先指定函数签名、类结构或全部文件清单。已有代码证据支持时可列关键文件；证据不足时列关键系统区域。

## 技术事实与检索

需要技术版本、兼容性、breaking changes、推荐集成方式或外部 API 事实时，使用当前可用资料验证，不依赖过期记忆。

检索预算：

- 先用少量高区分度关键词确认关键事实。
- 如果已有资料足以支持技术栈、风险判断和 Phase 排序，停止检索。
- 只有缺少必要版本、兼容性、部署约束、API 行为或用户要求全面比较时继续查。
- 不为润色、非关键示例或已可泛化的描述继续检索。

没有证据时，把对应内容标为需要确认的风险或假设，不要写成已验证事实。

## 输出要求

`DEV-PLAN.md` 至少包含：

- 项目名称和计划状态。
- 有序 Phase 列表。
- 每个 Phase 的 Goal、User-visible result、Scope、Dependencies、Key areas/files、Acceptance evidence、Non-goals、Status。
- Requirements Coverage：核心需求到 Phase 的映射。
- Risk Checks：需要前置验证的技术或产品风险。
- Technical Stack：已确认技术栈和证据状态。
- Data Model：如涉及持久化，列出表、实体或存储对象及首次引入 Phase。
- Execution Rules：dev-builder 执行 Phase 时必须遵守的验证和状态更新规则。

保持计划具体，但不要重复 Product Spec、Architecture 或 Design Brief 全文。

## 质量检查

输出或更新计划前检查：

- Product Spec 的核心需求都有 Phase 覆盖。
- Phase 顺序不存在未满足依赖。
- 每个 Phase 都有进入条件或前置依赖、完成标准和验收证据。
- 高风险未知没有被全部推迟到最后。
- 已完成 Phase 未被默认改写。
- 没有未完成标记、模糊待定语、"类似 Phase N" 或 "完善相关功能" 等占位表达。

## 停止规则

- Product Spec 不足以建立需求覆盖时，报告最小缺口并停止。
- 架构决策阻塞 Phase 排序时，交给 architecture-builder 或请求用户确认 ADR。
- 多种技术路线会显著改变计划时，给出具体选项和取舍，请用户确认后继续。
- 覆盖、依赖、验收三项检查通过后停止继续细分。
- 如果用户只需要高层路线图，不强行输出实现级文件路径。

## 协作关系

- 上游：product-spec-builder、design-maker、architecture-builder、main-controller。
- 下游：goal-creator、dev-builder、release-builder、independent-reviewer。
- dev-planner 维护 `DEV-PLAN.md` 的结构和 Phase 语义；dev-builder 负责执行、验证和提出计划变更建议。
