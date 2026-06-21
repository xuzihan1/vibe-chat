# Goal: Phase 3 确定性匹配与诚实等待

Goal ID: `GOAL-P3-001`
Status: `Local implementation complete; browser and independent review blocked`
Sources: `DEV-PLAN.md` Phase 3; `Product-Spec.md` FR-003, FR-004, FR-007, FR-008, FR-009, FR-010; `ARCHITECTURE.md` MOD-005–MOD-007; UI-004 asset

## Outcome

用户按已选形态进入真实候选搜索；合格候选按固定算法稳定匹配，8 秒无合格候选时持续获得继续等待、主动切换、AI 陪伴入口或退出等诚实选择。

## Scope

- 实现全部硬过滤、六项评分、55 分阈值、两位小数、稳定排序与并列规则；LLM 不决定候选。
- 实现 SQLite 等待池、房间候选、画像版本、容量与原子录取约束。
- 实现 UI-004 搜索、成功、停止、8 秒空候选和用户主动兜底操作。
- 匹配理由仅使用允许公开维度；测试候选工具不得从正常模式可达。

## Non-goals

- 不降低阈值制造成功，不做长期推荐/后台匹配，不实现正式消息或 AI 兜底生成。

## Acceptance Criteria

- Product Spec 八项算法验收矩阵、分项分数、过滤原因、总分和重复运行稳定性全部自动化通过。
- 并发证据证明用户不进入两个会话，房间不超 4 人，失效/满员/结束房间不可录取。
- 真实计时证明无合格候选 8 秒后出现全部兜底；系统不自动切换，退出后不再是候选。
- 匹配理由不含他人原文、分数、经历或身份；UI-004 无假候选、假人数或假进度。
- 最终代码通过相关构建/检查/测试、独立 Review 与 completion gate。

## Required Evidence

- 算法矩阵、属性/重复排序、并发原子性、8 秒计时、隐私理由测试；UI-004 状态截图与可访问性检查；Review/Gate 路径。

## Autonomy

- Agent may: 在 ARCHITECTURE 的事务与数据所有权内决定纯领域模块和索引细节。
- Ask user before: 改权重/阈值/并列规则、数据库/实例模型、外部调用、部署、提交或发布。

## Stop Rules

- 仅在 GOAL-P2-001 通过后开始；标准、Review、Gate 全通过后停止。
- 并发正确性无法在当前架构内满足时停止并路由 architecture-builder；重复故障转 bug-fixer。

## Current Execution Status

Updated: 2026-06-21

- Implemented deterministic 1v1 and room hard filters, all six score components, 55-point threshold, two-decimal totals, stable tie-breaking and privacy-safe reasons in `backend/app/matching.py`.
- Added SQLite waiting pool, room/member capacity, single-session membership, `BEGIN IMMEDIATE` atomic admission, leave cleanup and exact 8-second fallback options.
- Added UI-004 local flow: real waiting status, no fake percentages/people, explicit continue/switch/AI-prepared/exit choices, and a Phase-4 boundary after successful matching.
- Fresh final checks: backend 28 tests passed, including algorithm matrix, room capacity, timing and concurrent duplicate admission; frontend 9 tests, typecheck and lint passed. Production build passed after the final application source change.
- Manual browser replay and clean-context independent review were skipped at the user's request to accelerate before timeout. This Goal is not marked Completed.
