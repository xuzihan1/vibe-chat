# Goal: Phase 4 1v1 与任务型聊天室实时闭环

Goal ID: `GOAL-P4-001`
Status: `Local implementation complete; public WSS and independent review blocked`
Sources: `DEV-PLAN.md` Phase 4; `Product-Spec.md` FR-005, FR-006, FR-009; `ARCHITECTURE.md` FLOW-003/FLOW-004 and IF-005/IF-006; UI-005/UI-006 assets

## Outcome

两个真人客户端可完成匿名 1v1 双向聊天；2–4 人可完成三类任务房的进入、开聊、中途加入、历史共享、成员变化、退出和临时数据删除闭环。

## Scope

- 每轮生成不可编辑、重新匹配会变化且不映射人口属性的匿名昵称与声纹种子。
- 实现 UI-005 房间说明、1 人等待、2 人开聊、3/4 人加入、满员/失效和历史共享规则。
- 实现 UI-006 消息 1–500 字符、发送状态、服务端顺序、去重、成员/系统事件。
- 落实 1v1/房间不同结束与删除语义；刷新等同退出，不恢复；Phase 5 前禁止 AI 通道。

## Non-goals

- 不做断线重连、历史导出/重入、好友、举报后台、AI 主持、总结或长期消息存储。

## Acceptance Criteria

- 双客户端完成 1v1 双向收发；离开后不可发送，双方结束后历史不可恢复。
- 四客户端完成房间 1→2→3→4；第 5 人拒绝，第 3/4 人获完整本轮历史，原成员获加入事件。
- 最后一人离开即删除消息；刷新与显式退出服务端语义一致。
- 1/500/501 字符、失败、乱序/重复和生命周期测试通过；UI-005/UI-006 的 1440px、键盘、焦点、播报、长文本和缩放通过。
- 最终代码通过构建/检查/测试、独立 Review 与 completion gate。

## Required Evidence

- 双/四客户端日志与断言、容量/顺序/去重/清理测试、页面截图与可访问性结果、Review/Gate 路径。

## Autonomy

- Agent may: 在 IF-005 v1 与 SQLite owner 边界内决定内部事件处理和组件拆分。
- Ask user before: 更改实时协议/删除语义/匿名规则、外部部署、提交或发布。

## Stop Rules

- 仅在 GOAL-P3-001 和目标拓扑 WSS 证据通过后开始；缺少公网授权时标记外部依赖，不能宣称 Phase 4 完成。
- 连接/状态 owner 冲突路由 architecture-builder；重复故障转 bug-fixer。

## Current Execution Status

- Implemented temporary per-session nickname/voice seed, WSS chat join/history/message/member events, 1–500 validation, command deduplication and service ordering.
- Implemented 1v1 peer-leave send blocking and final cleanup; room members receive current-round history and room messages are deleted after the last presence leaves.
- Fresh local test `test_chat_flow.py` proves two-client send/receive, duplicate rejection, peer-leave blocking and zero retained messages. Full backend suite passed 31 tests.
- Public WSS, four physical browser clients, 1440px visual evidence and clean-context review remain blocked.
