# Goal: Phase 1 可运行骨架与高风险技术探针

Goal ID: `GOAL-P1-001`
Status: `Local implementation complete; external validation deferred`
Created: 2026-06-21
Owner: `goal-creator`
Execution owner: `dev-builder`
Plan reference: `DEV-PLAN.md` / `Phase 1: 可运行骨架与高风险技术探针`
Fact baseline: `Product-Spec.md` 2026-06-21-r52; `Design-Brief.md`; `Design-Coverage.md`; `ARCHITECTURE.md` Confirmed; `docs/adr/0001-single-instance-ephemeral-runtime.md` Accepted

## Outcome

交付一个可在本地运行、可部署到符合架构约束的公网环境的 VibeChat 最小纵向骨架。用户可在 1440px PC Web 的 UI-001 中选择 OpenAI 或 Anthropic、输入遮蔽的临时 API Key 并获得真实连接测试的进行中、成功或原位失败反馈；系统同时以最小 WSS 与 SQLite 探针证明单 FastAPI 实例的连接、消息顺序、离开/刷新清理、启动清理和临时状态所有权可行，且 API Key 不被持久化、记录或回显。

## Scope

- 创建 `frontend/` Next.js 应用、`backend/` FastAPI 应用，以及项目所需的最小共享协议、配置、启动、测试和本地开发入口。
- 实现 UI-001 的 Phase 1 范围：OpenAI/Anthropic Provider 选择、遮蔽 Key 输入、连接测试、未配置/测试中/失败/成功状态，以及已验证配置的可发现入口。
- 以 `design-assets/ui-001-api-config-desktop-v1.svg`、PC state atlas 和 `design-assets/vibechat-tokens-v1.json` 为视觉事实源，实现 1440px PC 基线、键盘焦点、状态播报和 `prefers-reduced-motion`。
- 按 `ARCHITECTURE.md` 的 MOD-001–MOD-004、IF-001、IF-002 和 DEC-004 建立统一 Provider seam 与 OpenAI/Anthropic 两个真实 Adapter；模型名来自部署配置，用户 Key 仅随单次 HTTPS 请求使用。
- 按 MOD-006、MOD-007、IF-005、IF-006、DEC-001 和 DEC-002 建立最小版本化 WSS 探针与 SQLite 迁移；验证双客户端连接、顺序消息、主动退出、刷新断开、临时行清理和进程启动清理。
- 增加最小安全边界：输入尺寸限制、CORS/WSS origin allowlist、稳定安全错误码、第三方异常归一化、请求/错误日志脱敏，以及禁止 Key 进入 URL、Cookie、WebSocket、SQLite、文件和响应。
- 提供可复现的本地运行、检查与探针说明；若用户授权并提供目标平台，则增加满足单实例、HTTPS/WSS 和 SQLite 可写卷约束的最小部署配置与公网探针证据。

## Non-goals

- 不实现完整情绪分析结果、情绪画像合同、风险闸门、匹配算法、等待体验、正式 1v1/房间聊天、AI 预聊、AI 陪伴或演示模拟参与者。
- 不实现账号、长期身份、长期数据库、聊天导出、断线恢复、多实例协调、Redis、移动端或平板布局。
- 不把模拟 Provider、静态成功状态、设计稿或旧测试输出当作两家 Provider 的真实连通证据。
- 不选择或更改产品行为、匹配规则、数据所有权、实时协议、数据库种类或多实例架构；这些变化必须路由给对应文档 owner。
- 不提交 Git、推送、发布、购买服务、创建外部资源或执行付费 Provider 调用，除非用户明确授权。
- 不因最终设计总览仍 Awaiting approval 而扩展 Phase 1；UI-001 已批准资产是本 Goal 的实现基准，但不得把视觉实现声明为全产品最终设计验收。

## Acceptance Criteria

- 前端和后端可由仓库内说明在干净本地环境启动；生产构建、类型/静态检查、lint 和相关自动化测试全部通过。— verify with 本轮最终代码上的安装、构建、检查与测试命令输出。
- UI-001 在 1440px PC 下覆盖未配置、测试中、失败、成功四种连接状态；错误靠近触发点并提供恢复动作，键盘顺序、可见焦点、状态播报及 reduced-motion 生效。— verify with 浏览器交互、可访问性检查和四态截图。
- Provider seam 对 OpenAI 和 Anthropic 使用同一内部连接测试合同；有效 Key 分别产生真实成功证据，无效 Key 均产生稳定配置错误并阻止继续，原始第三方异常不穿透 UI。— verify with Adapter 合同测试、两家真实调用记录的脱敏结果和无效 Key 失败测试。
- Key 写入 `sessionStorage` 后刷新仍可使用；关闭标签页后从新标签页不可恢复；Key 不进入 localStorage、Cookie、URL、WSS、SQLite、仓库文件、应用/代理日志或错误响应。— verify with 自动化或可复现浏览器生命周期检查、标记 Key 扫描和数据库/日志/响应审计。
- 后端仅在单次 Provider 请求生命周期内持有 Key，请求完成或失败后无应用级缓存、全局对象或持久副本。— verify with 代码审查、失败路径测试和运行时审计。
- SQLite 使用版本化迁移并对 Phase 1 最小临时连接/探针状态建立约束；应用启动清除上次进程残留的运行时行。— verify with migration、约束、重启与数据库内容测试。
- 两个独立客户端可通过同一公开 WSS v1 协议连接、按服务端顺序互发探针消息并主动退出；刷新/断开会在锁定的超时内被服务端观察和清理，旧连接不能删除新连接状态。— verify with 双客户端集成测试及事件/数据库断言。
- 若已获目标平台与外部操作授权，公网环境在单 FastAPI 实例、SQLite 可写卷和 HTTPS/WSS 下连续运行探针至少 10 分钟，并通过双客户端消息、刷新断开、数据库写入和实例重启清理检查。— verify with 公网地址、脱敏运行日志和可复现步骤。
- 若目标平台、有效 Provider Key 或外部授权缺失，本 Goal 不得标为 Completed；最终状态必须明确列为 `Blocked on external validation`，同时本地可验证标准仍需完成并提供证据。
- 最终变更必须产生一份新的独立 Review Report，并由 quality-gates 对 completion 作出 allow/warn/block 记录。— verify with `.codex/reviews/` 和 `.codex/gates/` 中引用 `GOAL-P1-001` 的新文件。

## Required Evidence

- 最终变更文件摘要，以及前端、后端、协议、迁移、安全边界和部署配置的关键路径。
- 本轮最终代码上实际运行的安装、构建、类型/静态检查、lint、单元/集成测试命令及退出结果。
- UI-001 四态 1440px 截图；键盘、焦点、状态播报和 reduced-motion 检查结果。
- OpenAI/Anthropic 有效与无效 Key 的脱敏结果；不得记录 Key、可恢复片段、原始敏感输入或第三方完整错误正文。
- 标记 Key 在 sessionStorage 生命周期、日志、错误响应、SQLite、文件、URL/Cookie/WSS 中的审计结果。
- SQLite 迁移/约束/启动清理，以及 WSS 双客户端顺序、退出、刷新和旧连接隔离的测试结果。
- 获授权时提供目标公网拓扑、10 分钟探针、重启清理和复现步骤；未获授权时列明缺失的具体外部输入。
- 独立 Review Report 与 completion Gate Result 的路径和结论。

## Autonomy

- Agent may: 在已确认技术栈和架构边界内选择兼容的当前稳定依赖版本、测试框架、目录细节、内部命名、日志库和可替换实现细节；修复验证发现的局部问题；为可重复测试增加不进入正常产品路径的测试 Adapter/fixture。
- Agent may: 在不改变 IF-005 语义的前提下，通过本地探针锁定 heartbeat、lease、超时和消息 envelope 的具体参数，并记录测试依据。
- Ask user before: 使用真实 Provider Key、产生可能付费的请求、选择或创建公网平台资源、部署或发布、安装需要系统级权限的软件、提交或推送 Git、改变数据库/实时协议/单实例边界、扩大 Phase 1 产品范围。
- Route to `dev-planner`: 更新 `DEV-PLAN.md` 中已过时的“ARCHITECTURE.md 缺失”、Current phase 和 Technical Stack 状态；Goal 执行者只报告该漂移，不静默改写计划 owner 的事实。
- Route to `architecture-builder`: 目标平台迫使多实例、无可写 SQLite 卷、WSS 不可用且需要改变 IF-005，或需引入 Redis/外部数据库时。

## Stop Rules

- 所有 Acceptance Criteria 均有本轮最终代码的新鲜证据，独立审查通过且 completion gate 允许时，停止并报告 Goal 可完成。
- 本地实现和验证完成但缺少目标平台、有效测试 Key 或外部授权时，停止在 `Blocked on external validation`；列出已通过证据与用户需要提供的最小输入，不伪造或跳过真实验收。
- 单一实现/测试失败时依据错误证据进行合理修复并重跑受影响检查；同一根因在合理修复后重复失败，整理复现、日志和尝试，转交 `bug-fixer`。
- 公网平台在 60 分钟时间盒内无法通过 WSS、单实例或可写卷探针时停止该平台尝试并报告 RISK-001；不得临时改为多实例或分布式状态，改换平台需用户授权。
- SQLite 并发探针经缩短事务、索引/访问方式修正后仍不能保证顺序与安全清理时停止扩展，按 RISK-002 路由架构复核；不得用增大锁等待掩盖失败。
- 真实 Provider 合同在 60 分钟时间盒内仍不能统一时，保留 Provider 特定 Adapter 但不得破坏 IF-002；若仍失败，报告具体 Provider/模型阻塞，不降级为假成功。
- 发现 Product Spec、Design Brief、Architecture 或 DEV-PLAN 的冲突会改变产品行为、安全、数据所有权或验收标准时，停止受影响实现并交由对应 owner 或 main-controller 裁决。

## Document Contract Note

Decision: `warn`

- `ARCHITECTURE.md` 由 architecture-builder 拥有，当前状态为 Confirmed；`docs/adr/0001-single-instance-ephemeral-runtime.md` 为 Accepted，Phase 1 的架构前置条件已有事实证据。
- `DEV-PLAN.md` 由 dev-planner 拥有，但其 Plan Status、Blockers、实时协议和部署状态仍保留架构创建前的旧描述。该漂移不改变 Phase 1 已确认范围，但 dev-planner 应在不改产品事实的前提下同步状态。
- 本 Goal 只拥有 `GOAL-P1-001` 这一轮执行合同，不覆盖 Product Spec、Design Brief、Architecture 或 DEV-PLAN 的长期事实。

## Current Execution Status

Updated: 2026-06-21

- Local implementation exists under `frontend/` and `backend/`.
- Fresh local checks passed: backend 9 tests; frontend 4 tests, typecheck, lint and production build; npm audit reported 0 vulnerabilities; live two-client localhost WSS smoke passed.
- Sensitive marker scan found no browser probe marker in application logs or SQLite; after disconnect, runtime database contained 0 connections and 0 messages.
- Browser evidence is under `artifacts/phase-1/`; the available in-app viewport was 1280×720, so it does not satisfy the 1440px criterion.
- Completion remains blocked by valid OpenAI and Anthropic test Keys and authorization for real calls, a selected/authorized public deployment target, public WSS/SQLite/restart evidence, 1440px and real success-state screenshots, and a clean-context independent review.
- User decision on 2026-06-21: continue downstream phases using local processes only; Docker, public deployment and paid/live Provider calls remain deferred. This permits local dependency progression but does not satisfy or waive the external completion criteria.
