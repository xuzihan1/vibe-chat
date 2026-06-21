# Architecture: VibeChat

Status: Confirmed
Based on: `Product-Spec.md` 2026-06-21-r52
Last updated: 2026-06-21

## Architecture goal and scope

VibeChat P0 采用浏览器标签页、Next.js PC Web、单 FastAPI 实例、SQLite 临时事务库和双 LLM Provider Adapter 组成的前后端分离系统。架构只覆盖一次性匿名情绪分析、确定性承载匹配、临时实时聊天、AI 预聊/陪伴/演示参与者以及公网演示所需边界。

本架构不设计账号、长期身份、好友关系、长期业务数据、聊天导出、治理后台、断线重连、离线通知、移动端、长期分析数据或多地域高可用。SQLite 只承载当前在线会话所需的临时事务数据，不把 P0 变成长久保存聊天的产品。P0 目标是低复杂度、可审计、可在一天内稳定演示，而不是提前建设规模化社交平台。

Architecture Read：当前版本需要“浏览器标签页 + Next.js PC 前端 + 单 FastAPI 实例 + SQLite 临时事务库 + 双 LLM Adapter”的临时会话系统，核心约束是一天交付、无长期账号/历史、真实多人通信和 Key 不落盘。SQLite 是等待池、房间、会话与消息的权威数据所有者，进程内只保留 WebSocket 连接句柄；本轮只设计 P0 演示所需边界，不为未来规模化预建微服务。

当前置信度：高。Product Spec 的产品行为、数据生命周期和算法合同均已确认；用户已确认采用简单数据库，DEC-001 选择单 FastAPI 实例与 SQLite。仍需在 Phase 1 验证目标部署平台的可写持久卷、WSS 长连接和 SQLite 并发行为，这些验证已有明确失败回退，不再阻塞 Phase 排序。

## Context and constraints

| ID | Type | Constraint | Source | Architectural consequence |
|---|---|---|---|---|
| CON-001 | Confirmed product | 单日完成可公开演示的 P0 | Product Spec 已确认意图 | 优先单体后端、单数据库和窄接口；不建设未来服务拆分 |
| CON-002 | Confirmed runtime | Next.js + FastAPI 前后端分离 | NFR-001 | 浏览器与后端是独立网络运行时，所有跨边界输入均需校验 |
| CON-003 | Confirmed external | OpenAI 与 Anthropic 标准接口均需支持 | NFR-002 | 建立一个真实 Provider seam 和两个 Adapter，业务模块不依赖厂商 SDK 形状 |
| CON-004 | Confirmed security | 用户 Key 仅在当前标签页保留；后端只在单次调用期间使用且不得持久化或记录 | FR-011、NFR-006 | Key 不进入实时状态、数据库、日志、WebSocket 或错误对象；每次 AI 请求显式携带 |
| CON-005 | Confirmed data | 无账号；情绪、预聊和聊天均为临时数据，存在明确删除语义 | FR-006、FR-009、产品数据 | SQLite 只保存活动流程的结构化临时状态；按退出规则事务删除，不做备份、导出或长期保留 |
| CON-006 | Confirmed behavior | 最终候选过滤、评分和排序必须完全确定性 | FR-004 | 匹配引擎为进程内纯领域模块；LLM 不能读取候选池或决定配对 |
| CON-007 | Confirmed safety | 风险 2 禁止任何真人匹配；风险 1/零承载只走受限路径 | FR-008、FR-010 | 风险闸门位于入池命令边界，不能只在前端隐藏按钮 |
| CON-008 | Confirmed realtime | 真人客户端必须真实双向收发；刷新视为退出且不恢复 | FR-005、FR-006、NFR-005 | 后端需要权威 presence、顺序化消息和断开清理；P0 不实现 resume token |
| CON-009 | Confirmed UI | PC 1440，完整加载/空/失败/安全状态，支持键盘与 reduced motion | Design Brief、Design Coverage | 前端状态机必须由真实后端结果驱动，不以动画冒充进度 |
| CON-010 | Observed | 仓库当前只有事实文档和设计资产，无应用代码、部署清单或目标平台 | Workspace inspection | 架构描述目标状态；框架具体版本和平台限制在 Phase 1 锁定并验证 |
| CON-011 | Open risk | 目标公网平台是否支持长连接、单实例和 SQLite 可写持久卷尚未验证 | DEV-PLAN Risk Checks | Phase 1 必须完成 SQLite/WSS/刷新/退出公网探针，失败时回退到满足条件的平台 |
| CON-012 | Confirmed decision | 单 FastAPI 实例通过 SQLite 拥有共享临时业务状态 | 用户确认“用个简单的数据库” + DEC-001 | SQLite 提供事务、约束和可检查状态；进程内只拥有不可持久化的连接句柄；P0 不水平扩容 |

## System context

参与者与系统边界如下：

- **匿名用户 / 浏览器标签页**：不受信任输入源，也是用户 API Key、初始原文、预聊原文和当前情绪状态的标签页级持有者。关闭标签页后浏览器侧数据消失。
- **Next.js Web 应用**：在浏览器内呈现 UI-001–UI-008，维护前端流程状态，通过 HTTPS 调用 AI/API，通过 WSS 参与等待与聊天。它不拥有跨用户共享状态。
- **FastAPI 应用**：唯一受信任业务运行时，验证外部输入，调用 LLM，执行安全闸门、确定性匹配和实时协调；活动 WebSocket 句柄只存在该进程内。
- **SQLite 临时事务库**：FastAPI 独占访问的后端数据边界，权威保存在线参与者投影、等待池、房间、对话、消息和连接租约元数据；不保存 API Key、情绪/预聊原文或长期历史。
- **OpenAI / Anthropic**：外部不受系统控制的模型服务，只接收用户主动触发 AI 操作所需的最小文本和用户提供的 Key。错误被标准化，不允许供应商响应直接穿透 UI。
- **公网部署平台**：托管 Web、API 和 SQLite 可写卷。它必须支持 HTTPS/WSS、单 FastAPI 实例及数据库文件的受限写入；平台日志配置不得采集请求体或认证材料。

信任区分为：浏览器不受信任区、VibeChat 后端受信任进程区、第三方 LLM 外部区和部署平台运维区。Key 跨越浏览器到后端及后端到 Provider 两次信任边界，但不得进入任何共享实时状态。

## Module map

| ID | Module | Responsibility | Owns | Interface IDs | Depends on | Runtime |
|---|---|---|---|---|---|---|
| MOD-001 | Web Experience | 驱动 UI-001–UI-008、标签页生命周期、用户命令和可访问状态 | `TabSession`、用户 Key、初始/预聊原文、当前显示状态 | IF-001、IF-004、IF-005 | MOD-002、MOD-006 | Browser / Next.js client |
| MOD-002 | API Boundary | 校验 HTTPS 输入、标准化错误、关联临时连接身份并调用内部能力 | 请求级 correlation ID；不拥有业务或 Key | IF-001 | MOD-003、MOD-004、MOD-005 | FastAPI process |
| MOD-003 | AI Orchestrator | 执行情绪分析、预聊、匹配解释、AI 陪伴和演示消息；统一合同校验与安全失败 | AI 调用期间的短生命周期上下文；不持久化 | IF-002、IF-003 | MOD-004 | FastAPI process |
| MOD-004 | LLM Provider Seam | 把统一 AI 请求映射为 OpenAI/Anthropic 调用并标准化超时、错误和响应 | Provider Adapter 与部署侧模型配置 | IF-002 | External providers | FastAPI process |
| MOD-005 | Deterministic Matching | 执行画像不变量、风险入池闸门、1v1/房间硬过滤、评分、阈值和稳定排序 | 纯算法规则与匹配决定；不拥有在线状态 | IF-004 | None | FastAPI process |
| MOD-006 | Realtime Coordinator | 编排等待、匹配、房间、聊天和断开清理；拥有活动 WebSocket 连接句柄 | 连接注册表与不可持久化 socket 句柄 | IF-004、IF-005、IF-006 | MOD-005、MOD-007 | FastAPI process |
| MOD-007 | Runtime Store | 以 SQLite 事务维护临时业务状态、版本、容量、消息顺序和生命周期删除 | `Participant`、`WaitingEntry`、`Room`、`Conversation`、`Message`、`PresenceLease` | IF-006 | SQLite | FastAPI process + SQLite file |

seam 说明：

- MOD-004 是真实 seam，因为 OpenAI 与 Anthropic 的认证、请求、结构化输出和错误形状确实不同，且测试需要可控 Adapter。
- IF-001 与 IF-005 分离，因为无状态/请求级 AI 操作与有状态实时会话有不同的重试、顺序和凭据约束。
- MOD-005 不为每种评分项创建 Adapter；这些是已确认且稳定的纯领域规则，通过同一匹配接口测试。
- MOD-007 是必要的持久化 seam：调用者只依赖临时运行时状态合同，SQLite 实现隐藏事务、schema 和删除细节，测试可使用隔离数据库。
- MOD-006 负责实时编排和 socket 交付，MOD-007 负责可事务化业务状态；二者不重复拥有同一数据。

## Dependency rules

- 依赖方向为 `MOD-001 → MOD-002/MOD-006 → MOD-003/MOD-005/MOD-007 → MOD-004/SQLite`；外部 Provider 只能经 MOD-004 访问，SQLite 只能经 MOD-007 访问。
- MOD-005 是纯确定性领域能力，不依赖网络、UI、LLM Provider、时钟实现或 MOD-006 的内部容器。时间、稳定 ID 和候选快照作为显式输入。
- MOD-007 拥有候选与房间状态；MOD-006 经 IF-006 获取不可变候选快照并交给 MOD-005，再经 IF-006 事务接受 `MatchDecision`。MOD-005 不访问数据库或写等待池/房间。
- MOD-003 不得读取完整候选池、调用 MOD-005 或覆盖 `MatchDecision`。匹配解释只接收去标识化、允许公开的决定摘要。
- MOD-001 不把前端缓存当作共享会话真相；聊天成员、消息顺序、房间容量和活动状态以 MOD-007 为准，并由 MOD-006 通过实时事件投影到客户端。
- Key 只能从 MOD-001 经 IF-001 到 MOD-002，再以请求局部参数传给 MOD-003/MOD-004；禁止进入 MOD-005、MOD-006、MOD-007、SQLite、WebSocket 事件、日志和错误详情。
- 模块间错误统一为稳定错误码和安全用户消息；第三方原始异常不能越过 MOD-004。

## Data ownership

| Data | Source of Truth | Writers | Readers | Copies / projections | Lifecycle and sensitivity |
|---|---|---|---|---|---|
| User API Key | MOD-001 `sessionStorage` | 用户、MOD-001 | MOD-003/MOD-004 仅单次调用期间 | HTTPS 请求内短暂复制；不得进入 WebSocket | 关闭标签页清除；最高敏感；不得记录、持久化、监控或回显 |
| Provider/model config | MOD-004 部署环境 | 部署 Owner | MOD-004 | 启动时进程内只读配置 | 非用户秘密；变更需重启或明确 reload |
| Initial/prechat text | MOD-001 `sessionStorage` | 用户、MOD-001 | MOD-003 仅主动调用期间 | AI 请求内短暂复制 | 重新表达或关闭标签页清除；敏感原文；后端不留存 |
| EmotionProfile | MOD-001 `sessionStorage` 在非实时阶段；MOD-007 的在线投影在等待/聊天阶段 | MOD-001 经已验证 AI 结果；MOD-007 只写经 IF-006 校验的在线投影 | MOD-005、MOD-006、当前用户 UI | 入池时复制匹配所需结构化字段，不复制原文 | 重新表达/关闭标签页清除浏览器真相；离开实时流程事务删除 SQLite 投影 |
| MatchIntent | MOD-001；入池后 MOD-007 拥有活动意图 | 用户命令、MOD-007 状态转换 | MOD-005、MOD-006 | 无长期副本 | 切换形态需用户命令；退出/刷新删除活动意图 |
| WaitingEntry | MOD-007 / SQLite | MOD-007 | MOD-005 通过版本化快照 | 匹配计算快照调用后丢弃 | 在线且等待期间；断开、匹配、退出或画像过期即事务删除 |
| Room | MOD-007 / SQLite | MOD-007 | MOD-005、MOD-006 | 客户端只读投影由事件更新 | 房间最后一人离开或结束即事务删除；无备份/导出 |
| MatchDecision | MOD-005 计算结果；接受后由 MOD-007 关联当前会话 | MOD-005、MOD-007 接受状态 | 当前用户、MOD-003 的去标识化解释路径 | 客户端只收到允许公开的理由 | 当前匹配期间；不长期保存评分或他人画像 |
| AnonymousIdentity | MOD-007 / SQLite | MOD-006 生成、MOD-007 写入 | 会话成员、MOD-001 | 客户端可见投影 | 每轮匹配创建，结束事务删除；不映射真实身份 |
| Conversation | MOD-007 / SQLite | MOD-007 | MOD-006、MOD-001 客户端投影 | 无第二权威副本 | 会话期间；按 1v1/房间结束规则事务删除 |
| Presence | MOD-007 的连接租约元数据；MOD-006 持有实际 socket 句柄 | MOD-006 经 MOD-007 更新租约；连接注册表只由 MOD-006 写 | MOD-006、MOD-005 | socket 注册表可由当前进程重建，不能跨重启恢复 | 断开/超时删除租约；启动时所有旧租约与临时会话统一清理 |
| Message | MOD-007 / SQLite | MOD-007 接受已验证消息 | 当前会话成员经 MOD-006 读取 | 成员客户端持有本轮只读显示副本 | 房间最后一人离开删除；1v1 最后参与者离开删除；不导出、不备份 |
| AI consent | MOD-001；活动 AI 参与者标记由 MOD-006 接收 | 用户、MOD-006 | MOD-003、MOD-006 | 仅本轮活动状态 | 标签页/会话级；不跨会话保存 |

一致性规则：MOD-007 使用短事务串行化同一参与者、房间和对话的状态转换，并用唯一约束、容量条件和版本字段防止重复配对/超员。匹配计算在事务外使用版本化快照；接受决定时在新事务内再次检查参与者/房间版本、容量与在线租约，失败则丢弃旧决定并重新计算。schema 由版本化迁移创建；P0 不做业务数据备份或导出，应用启动时清理上次进程留下的全部临时会话数据。

## Critical flows

### FLOW-001 — 配置并获得情绪理解

- Trigger and actor: 用户输入 1–500 字符、选择匹配形态并在需要时提供 Provider/Key。
- Preconditions: 输入通过前端初筛；用户主动发起；Provider 已选择。
- Steps and Interface IDs: MOD-001 经 IF-001 先测试连接；成功后发送最小分析请求；MOD-002 做边界校验；MOD-003 经 IF-002 调用选定 Adapter，并经 IF-003 校验完整画像；结果返回 MOD-001 显示。
- State changes: MOD-001 在 `sessionStorage` 保存 Provider、Key、原文、选定形态和已验证 EmotionProfile；后端请求结束后释放 Key 与文本引用。
- Idempotency, ordering, and concurrency: 每次提交带 `operation_id`；同一标签页只允许一个活动分析，过期响应由 MOD-001 丢弃；重试创建新 operation。
- Failure, retry, compensation, or degradation: 配置失败不启用 AI；Provider 超时、合同缺字段或运行错误统一失败并停止当前操作；不生成假画像、不进入等待池。
- Observable evidence: HTTP 状态与安全错误码、请求耗时、Provider 类别、合同验证结果；不记录 Key 或原文。
- Requirement IDs: FR-001、FR-002、FR-003、FR-010、FR-011、AI-001、NFR-002、NFR-003、NFR-005、NFR-006。

### FLOW-002 — 进入确定性承载匹配

- Trigger and actor: 用户在情绪理解或预聊收敛后点击立即匹配。
- Preconditions: EmotionProfile 合同有效、形态明确；风险 2 直接拒绝；活动连接已建立。
- Steps and Interface IDs: MOD-001 经 IF-005 建立实时连接并发送 `join_queue`；MOD-006 校验连接，经 IF-006 事务写入参与者/画像版本并读取候选快照，再经 IF-004 请求 MOD-005 执行硬过滤、评分、阈值和稳定排序；MOD-007 在事务中重新校验版本并原子接受；匹配结果由 MOD-006 通过 IF-005 推送。允许公开的决定摘要可经 IF-001/IF-002 生成温和解释，但不能改变决定。
- State changes: `Participant → WaitingEntry → Conversation`，或 `Participant → WaitingEntry → Room(waiting/active)`；失败时保持 WaitingEntry 或由用户退出。
- Idempotency, ordering, and concurrency: `join_queue` 以连接 ID + command ID 去重；SQLite 唯一约束保证同一参与者最多一个活动意图；接受阶段在单事务中使用版本、在线租约和容量条件，防止重复配对和房间超员。
- Failure, retry, compensation, or degradation: 8 秒无达到 55 分候选时发送 `no_match_options`，不降阈值、不自动切换；解释调用失败时显示 AI 错误并停止相关进入操作，不泄露候选数据。
- Observable evidence: 过滤原因计数、匿名算法用例 ID、分数/排序测试证据、等待耗时、匹配/无匹配结果；生产日志不含画像明细。
- Requirement IDs: FR-003、FR-004、FR-005、FR-007、FR-008、FR-010、NFR-003、NFR-004、NFR-005。

### FLOW-003 — 实时匿名聊天

- Trigger and actor: 1v1 匹配成功，或房间达到 2 人；已开始房间可接受第 3/4 人。
- Preconditions: MOD-006 中成员仍在线；会话未结束；房间容量小于 4；用户进入前已获知历史共享规则。
- Steps and Interface IDs: MOD-006 生成本轮 AnonymousIdentity 并经 IF-006 写入；通过 IF-005 发布会话快照；发送消息先经 IF-006 事务校验 1–500 字符、成员资格和会话状态，再分配会话内单调递增 `sequence` 并提交，提交后由 MOD-006 广播；新房间成员先从 MOD-007 读取当前完整本轮历史和成员快照，再进入后续实时事件流。
- State changes: Conversation/Room 成员、Message 序列、Presence 和状态事件更新。
- Idempotency, ordering, and concurrency: 每条客户端消息带 `message_id`，SQLite 唯一约束按会话去重；事务分配的服务端 sequence 决定顺序；房间 join 与消息提交使用短事务，不在数据库锁期间执行网络广播。
- Failure, retry, compensation, or degradation: 校验失败或会话关闭返回可操作错误；不自动重发不确定消息；连接断开进入 FLOW-004。
- Observable evidence: 连接、加入/离开、消息接受/拒绝和清理的结构化事件，只记录 ID、类型、长度、耗时和错误码，不记录正文。
- Requirement IDs: FR-005、FR-006、FR-009、NFR-001、NFR-004、NFR-005。

### FLOW-004 — 退出、刷新与临时数据清理

- Trigger and actor: 用户显式退出/重新匹配，浏览器刷新、关闭或连接断开。
- Preconditions: 活动等待项或会话可能存在。
- Steps and Interface IDs: 显式退出经 IF-005 发送 `leave` 后关闭；非正常断开由 MOD-006 的连接生命周期检测；MOD-006 经 IF-006 在单事务内移除 WaitingEntry/PresenceLease、更新成员并执行到期删除，提交后广播状态。
- State changes: 等待用户事务删除；1v1 一方离开后会话不可发送，最后一方离开后关联行级联删除；房间成员移除，最后一人离开后 Room/Conversation/Message 在同一事务删除。刷新后新的页面从 MOD-001 `sessionStorage` 恢复 Provider、Key 和情绪状态，但不会恢复旧实时连接或会话。
- Idempotency, ordering, and concurrency: `leave` 和断开清理可重复；协调器按连接世代号忽略迟到事件，避免旧连接删除新连接状态。
- Failure, retry, compensation, or degradation: 客户端未发送 leave 时由断开事件清理；平台无法及时报告断开是 Phase 1 验证风险，P0 不声称断线恢复。
- Observable evidence: 离开原因、清理对象数量、清理耗时和对方状态事件；无正文。
- Requirement IDs: FR-006、FR-007、FR-009、FR-011、NFR-005、NFR-006。

### FLOW-005 — AI 预聊、陪伴与演示参与者

- Trigger and actor: 用户主动选择 AI 预聊/陪伴，或确认演示模式额外调用。
- Preconditions: 当前标签页有有效 Provider/Key；演示模式有当前会话确认；危机路径仍保留现实帮助出口。
- Steps and Interface IDs: MOD-001 经 IF-001 调用 MOD-003；预聊由 IF-003 校验更新后的完整画像并重新通过风险闸门；陪伴直接返回披露身份的 AI 内容；演示消息由 MOD-003 生成后，以明确 `participant_type=ai_simulated` 经 IF-005 交给 MOD-006。
- State changes: 预聊轮次只在 MOD-001 保存；更新画像替换旧标签页状态；AI 模拟参与者在 MOD-006 中计入房间容量，但永不进入真人 WaitingEntry。
- Idempotency, ordering, and concurrency: 每轮 AI 调用有 operation ID；最多 3 轮；迟到结果被丢弃；AI 模拟消息使用与真人消息相同服务端 sequence。
- Failure, retry, compensation, or degradation: AI 错误停止当前操作，不自动总结、不伪造消息；安全页 AI 不可用时静态现实帮助仍可用。
- Observable evidence: AI 操作类型、Provider、轮次、合同结果、错误码和耗时；不记录文本或 Key。
- Requirement IDs: FR-007、FR-008、FR-010、AI-002、AI-003、NFR-002、NFR-003、NFR-006。

## Interfaces and contracts

### IF-001 — HTTPS Application API

- Provider / consumers: MOD-002 提供；MOD-001 消费；内部路由到 MOD-003。
- Purpose and trigger: Provider 连通测试、情绪分析、预聊、匹配解释、AI 陪伴和演示消息生成。
- Input / output: JSON 请求包含 operation ID、Provider、该操作必要文本/结构化上下文；Key 使用专用敏感请求字段或认证头。响应为版本化成功 payload，或 `{code, user_message, retryable, operation_id}`。
- Preconditions and invariants: 请求体大小受限；所有字符串和枚举在 MOD-002 校验；Key 不得出现在响应；候选池和他人画像不是合法输入。
- Error semantics: 4xx 表示输入/配置/权限错误，502/503/504 表示 Provider/临时依赖错误；合同无效使用稳定 `AI_CONTRACT_INVALID`；不返回原始第三方正文。
- Validation and trust boundary: MOD-002 验证外部请求，MOD-003 再验证第三方结构化响应；CORS 只允许已配置 Web origin。
- Idempotency, ordering, and concurrency: 单个 operation 不自动跨网络重试；客户端只接受当前 operation；服务端可拒绝同标签页的重复活动操作。
- Performance or capacity contract: 超时由部署配置显式设定；UI 不显示虚假百分比；请求超时必须可观测。
- Compatibility, migration, and deprecation: 路径使用 `/api/v1`；P0 只做添加式字段演进，破坏性变化需同步前后端。
- Adapter strategy and test surface: API 合同测试覆盖两 Provider、错误映射、正文/Key 缺失于日志和响应。

### IF-002 — LLM Provider Capability

- Provider / consumers: MOD-004 提供；MOD-003 消费；OpenAI 与 Anthropic 为两个 Adapter。
- Purpose and trigger: 执行情绪结构化分析、预聊、解释、陪伴和演示消息。
- Input / output: 统一的任务类型、最小消息、期望 schema、Provider、请求级 Key；输出为统一文本或结构化结果及非敏感元数据。
- Preconditions and invariants: Key 只存在调用栈；模型由服务端配置；业务调用者不能传 Base URL/模型名；候选列表永不传入。
- Error semantics: Adapter 将认证、限流、超时、网络、内容拒绝、结构无效映射到稳定错误；原异常仅以脱敏 cause 链用于内部调试。
- Validation and trust boundary: 第三方响应不受信任；在 MOD-004 做尺寸/基本形状检查，在 MOD-003 做领域合同检查。
- Idempotency, ordering, and concurrency: 生成调用视为非幂等；P0 不自动重试以避免额外费用和重复输出；用户可显式重试。
- Performance or capacity contract: 每调用有硬超时与最大输出；并发上限由进程配置，超限返回可重试错误而非无限排队。
- Compatibility, migration, and deprecation: Adapter 隔离 SDK/API 变化；统一能力合同变化需同时通过两个 Adapter 契约测试。
- Adapter strategy and test surface: 测试 Adapter 用于错误和合同测试；真实验证必须分别调用 OpenAI 与 Anthropic。

### IF-003 — Emotion Profile Contract

- Provider / consumers: MOD-003 提供；MOD-001、MOD-005、MOD-006 消费。
- Purpose and trigger: 把不可信 LLM 输出转换为可显示、可安全入池的封闭领域对象。
- Input / output: 输入为第三方结构化响应；输出包含固定基础标签、最多 3 个展示标签、正负向、强度、唤醒度、处理阶段、对话需求、承载余量、风险、解释和真人适合性。
- Preconditions and invariants: 所有枚举/范围符合 Product Spec；风险 1 将承载上限钳制为 0；风险 2 的 `human_match_allowed=false`；缺字段整体失败。
- Error semantics: 任一字段缺失、越界或冲突返回 `AI_CONTRACT_INVALID`，不输出部分画像。
- Validation and trust boundary: 领域校验集中在 MOD-003；MOD-005 仍断言关键安全不变量，防止绕过 API 直接入池。
- Idempotency, ordering, and concurrency: 同一已验证对象不可变；更新画像创建新 `profile_version`，旧版本匹配决定失效。
- Performance or capacity contract: 纯内存校验，应在单次请求内完成。
- Compatibility, migration, and deprecation: P0 schema 版本固定为 v1；添加枚举或改变数值含义需要 Product Spec 变更和匹配测试更新。
- Adapter strategy and test surface: 所有调用者和测试使用同一验证器；代表性与恶意响应覆盖边界。

### IF-004 — Deterministic Match Capability

- Provider / consumers: MOD-005 提供；MOD-006 消费。
- Purpose and trigger: 对不可变 1v1 或房间候选快照返回过滤、分项、总分和稳定排序。
- Input / output: 输入为匹配形态、请求者画像、候选快照、入池时间和稳定 ID；输出为 `MatchDecision` 或无合格候选，以及可测试过滤原因。
- Preconditions and invariants: 风险 2 永远拒绝；所有 Product Spec 硬过滤先于评分；阈值 55；分数两位小数；产品化标签和 LLM 不可访问。
- Error semantics: 无候选是正常结果；非法画像/形态返回领域错误，不能当作空候选吞掉。
- Validation and trust boundary: MOD-006 只传 IF-003 验证后的画像；MOD-005 在入口断言安全关键范围。
- Idempotency, ordering, and concurrency: 相同输入产生字节等价排序结果；无内部可变状态；接受结果由 MOD-006 做版本和容量比较。
- Performance or capacity contract: P0 在线候选规模内同步完成；Phase 1/3 以确定性和正确性优先，不建立未经需求支持的复杂索引。
- Compatibility, migration, and deprecation: 算法版本与测试矩阵绑定；权重、阈值或并列规则变化必须源于 Product Spec 变更。
- Adapter strategy and test surface: 无生产 Adapter；使用纯领域单元/属性测试覆盖完整八项矩阵。

### IF-005 — Realtime Session Protocol

- Provider / consumers: MOD-006 提供；MOD-001 消费；MOD-003 仅通过受控内部命令提交 AI 模拟消息。
- Purpose and trigger: 建立活动连接，加入/离开等待，接收匹配与房间状态，收发聊天消息。
- Input / output: WSS 版本化 envelope `{type, command_id/event_id, connection_id, payload}`；客户端命令包括 join/leave/send；服务端事件包括状态、匹配、成员、消息、错误和关闭。
- Preconditions and invariants: 连接使用短期随机 connection token/ID，不使用 API Key；命令与当前参与者、profile version、conversation version 绑定；所有 payload 有尺寸与类型限制。
- Error semantics: 可恢复命令错误通过 error event 返回；会话无效、安全违规或协议不兼容时发送关闭原因并断开；错误不含正文或 Key。
- Validation and trust boundary: 每个客户端事件都在 MOD-006 边界验证成员资格、状态转换、容量和字符限制；不信任客户端时间、昵称、顺序或参与者类型。
- Idempotency, ordering, and concurrency: command ID 去重；服务端 event ID 与会话 sequence 定序；同一实体转换串行化；接受匹配前比较版本。
- Performance or capacity contract: 支持 Product Spec 的 2–4 人房与双客户端演示；心跳/断开检测参数由 Phase 1 公网探针锁定；不承诺无缝重连。
- Compatibility, migration, and deprecation: 协议版本 v1；不兼容客户端明确关闭，P0 不做双协议迁移。
- Adapter strategy and test surface: 内存协议测试、双/四客户端集成测试和目标公网 WSS 探针使用同一公开协议。

### IF-006 — Runtime State Store

- Provider / consumers: MOD-007 提供；MOD-006 消费；SQLite 是 P0 Adapter。
- Purpose and trigger: 事务维护在线参与者投影、等待项、房间、会话、成员、消息、连接租约和生命周期删除。
- Input / output: 版本化命令与查询，包括 join/leave、候选快照、接受匹配、加入房间、提交消息、读取会话快照和清理；输出为不可变领域对象或冲突结果。
- Preconditions and invariants: 不接受 API Key 或原始情绪/预聊文本；同一参与者最多一个活动意图；房间最多 4 人；消息 sequence 和 message ID 唯一；风险与容量条件在写事务内复核。
- Error semantics: 版本/容量/在线状态竞争返回可重算 conflict；schema/文件/磁盘错误返回 `STORE_UNAVAILABLE` 并停止当前操作，不回退到内存双写。
- Validation and trust boundary: MOD-006 验证命令形状，MOD-007 通过数据库约束和事务再次保证安全关键不变量；所有 SQL 参数化。
- Idempotency, ordering, and concurrency: command/message ID 唯一约束去重；写操作使用短事务；外部 LLM 与网络广播不得在事务内执行。
- Performance or capacity contract: P0 单 FastAPI 实例、2–4 人房和演示规模；Phase 1/3 验证并发加入、消息顺序和清理延迟，失败不得通过提高锁等待掩盖。
- Compatibility, migration, and deprecation: schema 有显式版本和前向迁移；P0 发布前允许清空临时库重建，发布后破坏性变更仍需迁移或停机清空说明。
- Adapter strategy and test surface: 生产与集成测试均使用 SQLite，测试使用隔离临时数据库；领域测试不读取内部表结构，迁移/约束另有数据库测试。

## Runtime and deployment boundaries

P0 有四个部署/设备边界：

1. **浏览器标签页**：运行 Next.js 客户端；使用 `sessionStorage` 达成刷新保留、关闭标签页清除。每个标签页都是独立匿名会话，不共享 Key。
2. **Web 部署单元**：提供静态/服务端渲染资源，不拥有业务会话真相。它只需要公开 API/WSS 地址等非秘密配置。
3. **API 部署单元**：一个 FastAPI 进程/实例承载 MOD-002–MOD-007；活动 WebSocket 句柄只在该进程内。
4. **SQLite 数据卷**：仅 API 实例可读写，保存活动运行时业务状态。数据库文件不是聊天历史产品；不做备份或导出。应用每次启动先在事务中清理全部旧参与者、等待项、房间、会话和消息，因为 P0 不支持跨进程重启恢复。

公网入口必须终止 HTTPS/WSS，并把完整连接固定到同一 FastAPI 实例。SQLite 文件位于受限可写卷，API 以单 writer 进程访问。P0 禁止直接扩为多个 API 实例：即使共享数据库文件，WebSocket 句柄与事件投递也不会自动跨实例协调。若托管平台不能保证单实例、长连接或可写卷，优先切换到满足条件的平台；只有明确要求多实例时才重新进入架构变更。

启动时校验数据库路径/权限和 schema 版本，再事务清理旧临时数据；同时校验 OpenAI/Anthropic 模型名、允许的 Web origin、AI 超时、最大并发、协议版本和演示模式开关。用户 Key 不属于环境变量。优雅关闭应拒绝新匹配、通知现有连接服务停止并清理活动数据库状态；异常关闭后由下次启动统一清理，前端回到起始页。

## Trust, security, and privacy

- 所有浏览器输入、WebSocket 命令和 LLM 响应均不受信任；分别在 MOD-002、MOD-006 和 MOD-003 边界验证。
- Key 在 MOD-001 使用 `sessionStorage`，通过 HTTPS 仅随主动 AI 请求发送；禁止 URL/query、localStorage、Cookie、WebSocket、SQLite、全局后端对象、异常详情和日志。
- API 接入层关闭请求体日志；结构化日志采用字段 allowlist。日志只允许 correlation ID、匿名运行时 ID、Provider 类别、操作类型、长度、耗时、状态码和安全错误码。
- 情绪原文、预聊原文和聊天正文不进入日志、trace、metrics、analytics 或 crash report。测试证据使用合成文本。
- 服务端不接受客户端提供的昵称、参与者类型、风险降级、消息 sequence、房间人数或匹配分数；这些由权威模块生成。
- 真人与 AI 模拟参与者使用不同的 `participant_type`，由 MOD-006 生成/验证。AI 模拟者永不成为真人候选，且所有事件携带不可由客户端覆盖的披露类型。
- 风险 2 的真人阻断在 MOD-005 与 MOD-006 两处形成深防御；UI 隐藏不是安全控制。
- CORS/origin allowlist、WSS origin 检查、请求/消息尺寸限制、AI 并发限制和基础速率限制保护公网演示，P0 不宣称账号级防滥用。
- P0 有 SQLite 临时事务库，但无业务数据备份、导出和跨重启恢复。删除必须是明确事务删除并通过外键/约束覆盖关联行；启动清理是异常退出的兜底，不替代正常生命周期删除。用户关闭页面后第三方 Provider 自身的数据处理不由本系统控制，产品不额外扩展未确认提示。

## Observability and operations

- 使用结构化日志记录：启动配置/schema 校验、HTTP/WS 操作类型、非敏感 ID、状态转换、错误码、耗时、队列长度、房间人数、事务冲突/忙碌计数、清理数量和 Provider 类别。
- 指标只包含聚合技术量：活动连接数、等待项数、活动会话/房间数、AI 调用成功/错误/超时计数、匹配/无匹配计数、消息接受/拒绝计数和清理延迟；不含文本、标签、画像维度或 Key。
- 关键追踪关联使用随机 correlation/operation/connection/conversation ID；这些 ID 不跨浏览器标签页长期稳定。
- Phase 1 运维证据必须包含：SQLite 迁移/约束/启动清理、两 Provider 连通、无效 Key、WSS 公网连接、刷新断开、日志与数据库脱敏、实例重启行为。
- 回滚采用前后端上一可用构建；因为没有持久迁移，回滚不处理数据迁移，但会结束全部活动临时会话。发布前需显式接受该影响。
- P0 告警只要求能观察 API 不可达、WSS 连接失败率和 AI Provider 错误激增；不建设复杂 SRE 平台。

## Architecture decisions

| Decision | Status | Requirement / constraint | Chosen direction | Alternatives | Consequences | ADR |
|---|---|---|---|---|---|---|
| DEC-001 运行时状态所有权 | Confirmed by user | CON-001、CON-005、CON-008 | 单 FastAPI 实例 + SQLite 临时事务库；内存仅存 WebSocket 句柄 | 纯进程内状态；Redis 共享状态 + 多实例 | 状态可检查、约束与事务清楚；增加 schema/清理责任，仍不能水平扩容或跨重启恢复会话 | `docs/adr/0001-single-instance-ephemeral-runtime.md` |
| DEC-002 实时协议 | Confirmed by architectural fit, pending Phase 1 validation | FR-006、NFR-005 | WSS 双向事件协议 | HTTP polling；SSE + HTTP send | 与双向聊天/presence 最贴合；需平台长连接支持，失败时优先换平台 | Not required，易替换且有窄 IF-005 |
| DEC-003 LLM 供应商隔离 | Confirmed | NFR-002 | 单一 IF-002 + OpenAI/Anthropic 两 Adapter | 业务代码直接调用两个 SDK | 合同统一、错误可测、升级局部化；增加一个必要 seam | Not required，直接由双供应商需求推出 |
| DEC-004 Key 传递 | Confirmed by Product Spec | FR-011、NFR-006 | 浏览器 sessionStorage 持有；每次 AI HTTPS 请求传入；请求结束释放 | 浏览器直连 Provider；后端会话缓存 Key | 后端可统一提示/校验但 Key 短暂穿越后端；要求严格禁日志 | Not required，产品合同已明确 |
| DEC-005 匹配与状态分离 | Confirmed | FR-004 | MOD-005 纯确定性计算，MOD-007 事务提交状态 | 匹配模块直接写表；LLM 选候选 | 可复现、易测并避免算法/存储耦合；接受时需版本复核 | Not required，由确定性和并发不变量推出 |
| DEC-006 浏览器/后端画像所有权 | Confirmed | FR-009、FR-011、产品数据 | 浏览器持有标签页真相；SQLite 只在实时阶段持有经验证的匹配投影 | 后端长期 session；只信任客户端画像 | 满足刷新复用和后端最小留存，同时入池仍受服务端验证 | Not required，可逆且由生命周期合同推出 |

## Risks and validation

| Risk / assumption | Impact | Evidence now | Minimum validation slice | Pass / fail signal | Owner | Fallback |
|---|---|---|---|---|---|---|
| RISK-001 目标平台不支持稳定 WSS/单实例/SQLite 可写卷 | 实时聊天与状态所有权失效，阻塞 Phase 2–4 | 平台尚未选定 | Phase 1 部署最小 API/WSS/SQLite，两个浏览器连接、事务写入、双向消息、刷新断开、重启清理和 10 分钟稳定性；时间盒 60 分钟 | 全部事件顺序正确、刷新被检测、数据库可写且重启清理完成 | Dev Owner | 改用明确支持 WSS 单实例和可写卷的平台；不在 P0 临时引入分布式状态 |
| RISK-002 SQLite 并发事务在匹配/消息路径发生不可接受冲突 | 加入失败、消息延迟或状态竞争 | 用户已确认简单数据库，尚无实现证据 | Phase 1/3 用 4 客户端并发 join/send/leave，记录冲突、顺序与清理；时间盒 60 分钟 | 无重复配对/超员/丢序；冲突可快速重算或安全报错 | Dev Owner | 缩短事务、调整索引/访问模式；仍失败则改用单写队列，非必要不升级数据库 |
| RISK-003 `sessionStorage` 关闭清除语义在目标浏览器不符合预期 | Key 生命周期不满足 NFR-006 | Web 平台通用能力尚未在项目验证 | 自动/人工测试刷新、同标签导航、关闭标签后新开；检查 Key 不可恢复 | 刷新保留且关闭后新标签不可访问为通过 | Dev Owner | 缩短为仅内存持有，但会失去刷新保留并需产品决策 |
| RISK-004 两 Provider 的结构化输出差异 | 画像合同不稳定，阻塞匹配 | 仅有产品合同 | 用同一合成输入真实调用两个 Adapter，验证 schema、错误和缺字段路径；时间盒 60 分钟 | 两者均可得到 IF-003 完整对象，错误可标准化 | Dev Owner | 使用供应商各自最佳结构化机制，但保持 IF-003；仍失败则报告 Provider/模型阻塞 |
| RISK-005 Key/原始敏感文本被框架默认日志或 SQLite 捕获 | 严重隐私违约 | 尚无代码/日志/schema | 发送标记 Key/文本，检查数据库、应用、代理、错误和追踪输出 | Key、情绪/预聊原文均不在 SQLite 或输出；聊天正文仅在活动消息表且按规则删除 | Dev Owner | 修正 schema/DTO、关闭请求体采集，改用 allowlist 后重验 |
| RISK-006 断开检测延迟留下幽灵候选 | 错配、房间容量错误 | WSS 方案尚未验证 | 正常 close、刷新、浏览器强关、网络中断四类测试 | 在锁定超时内从候选/房间移除，旧连接不能影响新连接 | Dev Owner | 调整 heartbeat/lease；平台无法支持则更换平台 |
| RISK-007 解释生成失败卡住已确定匹配 | 用户看不到匹配结果，状态难补偿 | Product Spec 要求 AI 错误停止当前操作 | Phase 3 验证“决定后、进入前”解释失败的状态机与重试 | 不泄露、不进入半会话、用户可重试或退出 | Dev Owner | 使用只含允许维度的确定性解释模板需先回到 Product Spec 确认 |
| RISK-008 设计最终总览尚未明确批准 | 视觉收口不能声明最终通过 | Design Coverage 标记 Awaiting approval | Phase 6 前获取 Final review 确认 | 用户明确批准为通过 | Product/Design Owner | 保持 Working，不影响架构和前 5 Phase 功能实施 |

## Change impact

这是 Greenfield 目标架构，当前仓库没有应用实现可迁移。创建代码时必须维持以下边界：

- 前端可自由组织组件，但不得拥有跨用户状态或直接决定风险/匹配。
- 后端必须保持 MOD-005 的纯确定性与 MOD-007 的唯一业务状态所有权；MOD-006 只拥有 socket 句柄，不得把等待池、房间或消息复制为第二权威内存状态。
- 选定部署平台后，只更新运行时配置和 RISK-001 证据；若平台没有可写卷或迫使多实例，则属于架构变更而非普通配置。
- Provider SDK/模型版本在 Phase 1 锁定，更新只应影响 MOD-004 与契约测试。
- SQLite schema 使用版本化迁移。迁移不得增加 Key、原始情绪/预聊文本或长期历史字段；任何 Redis、外部数据库或多实例引入都会改变数据所有权与部署形状，必须先更新本文件并新增 superseding ADR。

## Requirement traceability

| Requirement ID | Module IDs | Flow IDs | Interface / constraint / validation | Coverage note |
|---|---|---|---|---|
| FR-001 | MOD-001、MOD-002、MOD-003 | FLOW-001 | IF-001、IF-003 | 输入边界、提交去重、失败停止和标签页原文生命周期 |
| FR-002 | MOD-001、MOD-003 | FLOW-001 | IF-003、CON-009 | 完整画像、低置信度与可访问展示 |
| FR-003 | MOD-001、MOD-006 | FLOW-001、FLOW-002 | IF-005 | 用户形态命令是权威输入，系统不自动切换 |
| FR-004 | MOD-005、MOD-006、MOD-007 | FLOW-002 | IF-004、IF-006、DEC-005 | 纯确定性过滤/评分和 SQLite 版本化原子接受 |
| FR-005 | MOD-001、MOD-005、MOD-006、MOD-007 | FLOW-002、FLOW-003 | IF-004、IF-005、IF-006 | 三类房、2–4 人、等候/自动开聊和历史说明 |
| FR-006 | MOD-001、MOD-006、MOD-007 | FLOW-003、FLOW-004 | IF-005、IF-006、CON-008 | 实时消息、匿名身份、事务顺序与删除语义 |
| FR-007 | MOD-001、MOD-006、MOD-007 | FLOW-002、FLOW-004、FLOW-005 | IF-005、IF-006 | 8 秒无匹配和用户主动兜底，不造假候选 |
| FR-008 | MOD-003、MOD-005、MOD-006、MOD-007 | FLOW-001、FLOW-002、FLOW-005 | IF-003、IF-004、IF-006、CON-007 | 风险合同、双层真人阻断和静态安全出口 |
| FR-009 | MOD-001、MOD-006、MOD-007 | FLOW-004 | IF-005、IF-006 | 显式/刷新退出、重匹配和事务清理 |
| FR-010 | MOD-001、MOD-003、MOD-005 | FLOW-001、FLOW-005 | IF-003、IF-004 | 承载可选、风险钳制和保守入池 |
| FR-011 | MOD-001、MOD-002、MOD-004 | FLOW-001、FLOW-004 | IF-001、CON-004、DEC-004 | 无账号、连接测试、标签页 Key 与后端请求级使用 |
| AI-001 | MOD-003、MOD-004 | FLOW-001 | IF-002、IF-003 | 双 Adapter、完整结构合同、失败不降级 |
| AI-002 | MOD-001、MOD-003 | FLOW-005 | IF-001、IF-003 | 最多三轮、版本化更新和风险重验 |
| AI-003 | MOD-001、MOD-003、MOD-006、MOD-007 | FLOW-005 | IF-001、IF-005、IF-006 | 陪伴/演示确认、身份隔离、容量计数和失败停止 |
| NFR-001 | MOD-001、MOD-002、MOD-006、MOD-007 | FLOW-001–FLOW-005 | CON-002、Runtime boundaries | Next.js/FastAPI/SQLite 与公网 HTTPS/WSS |
| NFR-002 | MOD-003、MOD-004 | FLOW-001、FLOW-005 | IF-002、DEC-003 | OpenAI/Anthropic Adapter 与部署侧模型配置 |
| NFR-003 | MOD-001–MOD-007 | FLOW-001–FLOW-005 | IF-001、IF-002、IF-005、IF-006、RISK-001 | 真实状态、存储失败停止、无静态假成功 |
| NFR-004 | MOD-001、MOD-005、MOD-006、MOD-007 | FLOW-002、FLOW-003 | IF-004、IF-005、IF-006、Trust section | 临时身份、去标识化解释和最小响应 |
| NFR-005 | MOD-001、MOD-002、MOD-006、MOD-007 | FLOW-001–FLOW-004 | IF-001、IF-005、IF-006、CON-009 | 所有异步动作有明确状态；无断线恢复 |
| NFR-006 | MOD-001、MOD-002、MOD-003、MOD-004 | FLOW-001、FLOW-004、FLOW-005 | IF-001、IF-002、CON-004、RISK-005 | Key 标签页生命周期、单次调用与日志审计 |
