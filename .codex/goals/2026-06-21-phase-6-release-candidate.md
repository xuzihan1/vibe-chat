# Goal: Phase 6 设计收口与公网候选版

Goal ID: `GOAL-P6-001`
Status: `Local release candidate complete; formal release gates blocked`
Sources: `DEV-PLAN.md` Phase 6; all confirmed Product Spec requirements; `Design-Coverage.md`; final PC overview/state/component assets; `ARCHITECTURE.md`

## Outcome

形成符合最终批准 PC 设计、可访问、可审计且能稳定公网演示的 VibeChat 发布候选版，全部产品、AI 与非功能需求均有最终代码上的新鲜证据。

## Scope

- 对照最终批准的 overview、state atlas、组件表与 tokens 收口全部页面和交互状态。
- 完成键盘、读屏播报、对比度、缩放、大字体、长文本/昵称和 reduced-motion 验收。
- 回归核心/失败路径、Key/隐私、算法、并发和公网部署；移除正常模式可达的测试夹具。
- 完成 README 的配置、启动、测试、部署、双 Provider、演示披露和 P0 边界。
- 准备线上地址、3–6 分钟演示脚本/证据和 100 字内产品介绍所需材料，但不替代 release-builder 发布。

## Non-goals

- 不新增产品范围、移动端、长期持久化、治理后台或增长埋点；不自动提交、推送或不可逆发布。

## Acceptance Criteria

- 最终前后端生产构建、静态检查、单元/集成/E2E 全部通过。
- FR-001–FR-011、AI-001–AI-003、NFR-001–NFR-006 覆盖矩阵均有本轮最终代码证据。
- 获授权的公网环境完成双 Provider、双/四客户端、8 秒无匹配、预聊、陪伴、演示 AI、运行错误和危机路径。
- 自动秘密扫描与人工日志/响应/临时存储审计无违规持久化。
- 1440px 全页面/状态通过最终设计对照且无阻塞可访问性问题；新独立 Review 为 PASS，Gate 允许完成。

## Required Evidence

- 最终命令结果、需求覆盖矩阵、公网演示记录、隐私审计、全页面截图/可访问性报告、README、Review/Gate 路径。

## Autonomy

- Agent may: 修复不改变上游事实的集成、视觉和测试缺陷，整理可重复验收材料。
- Ask user before: Final review 未批准时开始视觉最终验收、任何部署/付费调用、产品或架构变化、提交、推送和正式发布。

## Stop Rules

- 仅在 GOAL-P1-001 至 GOAL-P5-001 通过且用户批准 Design-Coverage Final review 后开始。
- 缺少公网/Provider/最终设计授权时停止在对应外部依赖，不将本地或旧证据冒充最终通过。
- Review 非 PASS 或 Gate 为 warn/block 时不得声明完成；修复后必须对最终状态重新验证、重新审查和门禁。

## Current Execution Status

- Local application scope from Phase 1–5 is integrated. README, requirement/evidence matrix and 3–6 minute demo script are present.
- Final fresh evidence: backend 31 tests passed; frontend 9 tests passed; TypeScript, ESLint and Next.js production build passed.
- Automated repository scan found no Key-like `sk-...` secret. Request logging records no request body, emotion text, prechat text, chat body or API Key.
- Formal release remains blocked by live Provider/public deployment evidence, final 1440px design approval, clean-context independent PASS and user release authorization.
