# Goal: Phase 5 AI 预聊、陪伴与披露式演示

Goal ID: `GOAL-P5-001`
Status: `Local implementation complete; live Provider and independent review blocked`
Sources: `DEV-PLAN.md` Phase 5; `Product-Spec.md` AI-002, AI-003, FR-007, FR-008, FR-010; `ARCHITECTURE.md` FLOW-005; UI-003/UI-007 and AI identity assets

## Outcome

用户可主动完成最多三轮 AI 预聊并保持原匹配形态，可从无匹配或安全页进入明确披露的 AI 陪伴；经主动确认后，演示模式可使用持续标注且与真人池隔离的 AI 模拟参与者。

## Scope

- 实现 UI-003 单问题轮次、提前结束、第三轮收敛、强负面停止、错误停止和完整画像重算/风险重验。
- 实现 UI-007 陪伴的正常、生成中、失败与来源语义；安全页现实出口始终保留。
- 实现演示模式确认、额外调用授权、`ai_simulated` 身份、容量计数、不同声纹种子和持续披露。
- 所有 AI 调用只由用户明确触发并使用当前标签页 Key；失败不伪造消息。

## Non-goals

- 不做未披露 AI、主持、自动规则提醒、退出总结、外部救援动作；AI 不决定匹配或代用户进入真人会话。

## Acceptance Criteria

- 预聊 1/2/3 轮、提前结束、强制收敛、形态保持、强负面停止和调用失败测试通过。
- 更新后危机样例被真人闸门拦截；未回答承载问题不推断高承载。
- 两个来源均可进入 AI 陪伴；AI 不可用时安全页现实下一步仍存在。
- 正常模式零 AI；演示模式先确认、AI 计入人数且所有可见位置持续披露。
- UI-003/UI-007/模拟聊天的 1440px 与可访问性检查，以及最终 Review/Gate 通过。

## Required Evidence

- 预聊/安全重验/授权/身份隔离测试，双 Provider 脱敏真实调用证据，页面截图与可访问性记录，Review/Gate 路径。

## Autonomy

- Agent may: 在 AI-002/003 与 FLOW-005 内决定 prompt/DTO/组件的可测试实现细节。
- Ask user before: 付费调用、改变披露或安全规则、外部部署、提交或发布。

## Stop Rules

- 仅在 GOAL-P4-001 通过后开始；缺少真实调用授权时报告外部阻塞，不用静态 AI 内容冒充完成。
- 身份隔离或安全闸门无法保证时立即停止；重复缺陷转 bug-fixer。

## Current Execution Status

- Implemented explicit Provider-backed prechat (maximum three rounds), full profile recomputation and safety re-evaluation, disclosed AI companion, and confirmed `ai_simulated` demo generation.
- Normal chat never creates AI participants; demo output is added only after the user checks the extra-call confirmation and is continuously labelled `AI 模拟用户`.
- Provider failures stop the branch without fake replies; safety pages retain real-world actions when AI is unavailable.
- Contract tests pass locally for round cap and identity disclosure. Live OpenAI/Anthropic calls, 1440px evidence and clean-context review remain blocked.
