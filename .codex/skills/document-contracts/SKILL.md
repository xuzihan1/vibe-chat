---
name: document-contracts
description: 定义项目事实文档的结构、语义 owner、读写权限、引用关系、状态字段和更新规则；当组件读取/创建/更新 Product Spec、Design Brief、Architecture、DEV-PLAN、Goal、Review Report、Evolution Signal、prompt.txt，或文档冲突、漂移、缺失影响项目状态时使用。
---

# Document Contracts

维护组件之间共享文档的接口协议。目标是让项目状态可以从文件和证据重建，而不是依赖聊天历史或隐含约定。

## 开始前

对于需要读取文件或调用工具的合同检查，先发送一至两句简短进度说明，说明要检查哪些文档、owner 和引用关系。

读取最小充分材料：相关文档、目录结构、组件声明、Goal/Review/Gate 状态、用户决策和项目 `prompt.txt`。不要为了合同检查重写具体产品、设计或架构内容。

## 文档所有权

每类事实必须有唯一语义 owner：

| 文档 | Owner | 主要消费者 |
|---|---|---|
| `Product-Spec.md` | product-spec-builder | 设计、架构、计划、Goal、Review |
| `Product-Spec-CHANGELOG.md` | product-spec-builder | 计划、架构、Controller |
| `Design-Brief.md` | design-brief-builder | Design Maker、开发、Review |
| 设计文件/清单 | design-maker | 计划、开发、Review |
| `ARCHITECTURE.md` | architecture-builder | 计划、开发、Review |
| `docs/adr/*.md` | architecture-builder | 技术组件 |
| `DEV-PLAN.md` | dev-planner | Goal、开发、Review、发布 |
| Goal | goal-creator | 执行者、Reviewer、Gates |
| Review Report | independent-reviewer | Controller、开发、发布 |
| Evolution Signal | evolution-manager | Skill Builder、Controller、Gates |
| `prompt.txt` | 用户/项目维护者 | skill-builder、quality-gates、Skill Reviewer |

非 owner 发现语义问题时创建变更请求或报告冲突，不静默改写他人拥有的事实。

## 最低结构

合同应让下游能定位事实和状态：

- 稳定 ID：需求、设计点、架构决策、Phase、Goal、Review 和 Evolution Signal 应有可引用标识。
- 类型区分：事实、决定、假设、状态、证据和开放问题不能混写。
- 来源：用户决定、文档引用、代码证据、测试结果或审查报告。
- 状态：pending、accepted、changed、deprecated、blocked、done 等项目可识别状态。
- 更新时间和原因：重要变更记录触发原因和影响范围。

不要强制所有文档使用同一种模板；只要求下游依赖的字段稳定、可定位、可验证。

## 优先级与冲突

- Product Spec 管产品行为和范围。
- Design Brief 管设计方向；设计文件管理具体视觉数值。
- Architecture 与 ADR 管技术边界和重要决策理由。
- DEV-PLAN 管工作顺序，不改变产品事实。
- Goal 管一次执行合同，不覆盖长期文档。
- Review Report 记录一次独立审查结论，不可被覆盖。
- `prompt.txt` 管 Skill Prompt 编写原则，最新本地内容优先于旧 Skill 中复制的历史规则。
- 代码展示实际现状；与事实文档冲突时必须显式处理漂移。

发现冲突时标记涉及文档、owner、冲突字段、影响范围和建议路由，由 `main-controller` 决定下一步。

## 更新协议

- 需求变更先更新 Product Spec，再传播至设计、架构、计划和 Goal。
- 架构决策变化写入 Architecture 或 ADR，再更新受影响计划。
- Goal 完成后只更新状态、证据和引用，不把执行细节回灌全部文档。
- Review Report 生成新版本或新条目，不覆盖旧结论。
- Evolution Signal 保留原始触发、归类、处理状态和结果。
- Skill 创建或更新必须重新读取当前 `prompt.txt`，记录路径、修改时间和 SHA-256；旧 Skill 不因指南更新自动视为已迁移。

## 检查输出

输出合同检查结果：

```markdown
# Document Contract Check

Decision: consistent | warn | conflict | blocked

## Documents
- <文档> -> owner=<owner> -> status=<状态>

## Issues
- <冲突/缺失/漂移> -> owner=<owner> -> impact=<影响>

## Required Updates
- <谁更新什么，为什么>
```

如果只需定义新合同，输出最低字段、owner、读者、允许更新者、状态枚举和引用规则。

## 红线

- 不复制同一事实到多个文档并允许独立演化。
- 不让 Goal 成为第二份 Product Spec。
- 不把临时日志、工具缓存或聊天记录提升为正式事实源。
- 不由 Gates 或 Reviewer 静默修改需求。
- 不在多个 Skill 中复制并独立维护整份 GPT-5.5 指南。

## 停止规则

- 一致性检查通过：报告结果并停止，不进行内容层重写。
- Owner 不明确：要求 Controller 指定唯一 owner。
- 文档缺少稳定标识且下游依赖映射受影响：先补合同再继续。
- 冲突影响执行、审查或发布：停止并路由到对应 owner。
