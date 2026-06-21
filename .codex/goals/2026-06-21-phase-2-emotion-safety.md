# Goal: Phase 2 情绪理解与真人匹配安全闸门

Goal ID: `GOAL-P2-001`
Status: `Local implementation complete; external evidence and independent review blocked`
Sources: `DEV-PLAN.md` Phase 2; `Product-Spec.md` FR-001, FR-002, FR-003, FR-008, FR-010, FR-011, AI-001; `ARCHITECTURE.md`; UI-001/UI-002/UI-008 assets

## Outcome

用户输入 1–500 字符并选择 1v1 或聊天室后，获得受约束的情绪理解；平稳状态可选承载余量，强烈负面不被追问，明确危机始终被真人匹配闸门阻断并进入安全页。

## Scope

- 完成 UI-001 表达、形态选择、提交状态、错误与重新表达清除。
- 实现双 Provider 的 AI-001 结构化画像合同、完整校验、低置信度和保守失败。
- 实现 UI-002、UI-008、条件式承载余量及风险 0/1/2 的服务端确定性闸门。
- 落实标签页生命周期、最小响应和日志隐私边界；AI 预聊入口在 Phase 5 前不可伪装为已可用。

## Non-goals

- 不生成 AI 预聊/陪伴/模拟用户内容，不实现完整候选评分或正式聊天。
- 不改变 Product Spec 的画像枚举、风险规则、用户权限或安全文案事实。

## Acceptance Criteria

- 空值、1、500、501 字符、重复提交和重新表达清除均有自动化证据。
- 两 Provider 对代表样例返回完整可解析画像；缺字段、超时、运行错误原位停止且不产生假结果。
- 风险矩阵证明：风险 0 承载可选可跳过；风险 1 不追问且承载为 0；风险 2 永不进入任何真人候选或等待状态。
- UI-001/UI-002/UI-008 在 1440px 的关键状态、键盘、焦点、状态播报和非颜色单一传达通过检查。
- 响应与日志不暴露原文、画像分数、他人数据或 Key；最终代码有新独立 Review Report 与允许完成的 Gate Result。

## Required Evidence

- 最终代码的构建、静态检查、单元/集成测试结果；边界与风险矩阵；双 Provider 脱敏结果；三页截图与可访问性记录；隐私审计；Review/Gate 路径。

## Autonomy

- Agent may: 在既有合同内决定 DTO、验证库、状态机和测试组织，修复局部失败并重验。
- Ask user before: 真实付费调用、外部部署、产品/安全规则变化、跨 Phase 扩围、提交或发布。

## Stop Rules

- 仅在 GOAL-P1-001 通过后开始；全部标准有新鲜证据且 Review/Gate 通过时停止。
- 缺少真实 Provider 授权时完成可本地验证部分并报告外部阻塞，不以 mock 代替真实验收。
- 风险规则或画像合同发生上游冲突时停止并路由对应 owner；重复缺陷转 `bug-fixer`。

## Current Execution Status

Updated: 2026-06-21

- User authorized local-only progression while GOAL-P1-001 external evidence remains deferred; no Docker, public deployment or paid/live Provider call was used.
- Implemented the structured emotion profile contract, OpenAI/Anthropic adapter seams, deterministic risk/capacity invariants, UI-001 expression flow, UI-002 insight/care states, UI-008 safety route and refresh restoration.
- Fresh checks passed on the final local state: backend `pytest -q` 17 tests; frontend 8 tests, typecheck, lint and production build.
- Browser acceptance at the available 1280x720 viewport passed for standard, risk-1 care and risk-2 safety routes; refresh plus revalidation restored the prior analysis. Evidence is under `artifacts/phase-2/`.
- Marker scans of runtime logs and SQLite found no fixture Key or submitted expression text.
- Completion remains blocked by user-authorized live OpenAI/Anthropic evidence, 1440px acceptance evidence, and a clean-context independent review. Local progression to Phase 3 is allowed by the user's explicit decision, without marking this Goal Completed.
