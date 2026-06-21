# Development Plan - VibeChat

> 本文件跟踪开发阶段、当前状态与验收证据。dev-builder 开始实现前必须读取 `Product-Spec.md`、`Design-Brief.md`、`Design-Coverage.md`、本文件及已确认的 `ARCHITECTURE.md`。

## Plan Status

- Plan version: 2026-06-21-v1
- Plan basis: `Product-Spec.md` 2026-06-21-r52、已确认 `Design-Brief.md`、`Design-Coverage.md` 及 `design-assets/` 中的 PC 设计资产
- Current phase: Pre-execution architecture confirmation
- Completed phases: None
- Blockers: 尚无 `ARCHITECTURE.md`；实时通信、临时状态所有权、单/多实例部署和 API Key 请求边界必须在 Phase 1 开始前确认。最终设计总览的确认检查点仍为 Awaiting approval，不阻塞排期，但阻塞把视觉实现声明为最终验收版本。
- Delivery target: PC Web 1440，Next.js + FastAPI 前后端分离，公网可演示

## Pre-execution Architecture Confirmation

在 Phase 1 开始前由 `architecture-builder` 形成最小 `ARCHITECTURE.md`，至少锁定：

- 浏览器、Next.js、FastAPI、LLM Provider 之间的数据与信任边界，尤其是 API Key 仅在标签页和单次后端请求中的生命周期。
- 1v1/房间的实时通信协议、连接身份、离开/刷新检测、消息顺序与失败语义。
- 等待池、房间、消息和临时匿名身份的运行时所有权，以及单实例演示或共享临时存储的部署约束。
- 正常模式、演示模式、AI 陪伴三类参与者的隔离方式，以及防止 AI 被当作真人候选的约束。
- 前后端接口契约、日志脱敏边界、跨域和公网部署拓扑。

证据：`ARCHITECTURE.md` 能回答以上边界；如存在难以逆转的取舍，配套 ADR 已确认；不得以未记录的实现假设代替。

---

## Phase 1: 可运行骨架与高风险技术探针

**Goal**

- 建立可在本地和目标公网环境运行的最小前后端纵向链路，并在大规模开发前验证实时通信、双 Provider、临时 Key 和部署约束。

**User-visible result**

- 用户可打开 VibeChat PC 页面，选择 OpenAI 或 Anthropic、输入遮蔽的 API Key 并执行真实连通性测试；成功与失败均有明确原位状态。

**Scope**

- 搭建 Next.js 前端、FastAPI 后端、共享 API 契约、环境配置和基础测试入口。
- 实现 UI-001 的 Provider/Key 配置最小闭环，以及两个 Provider 的真实连通性适配探针；界面不出现 Base URL、模型名或高级参数。
- 验证浏览器标签页内“刷新保留、关闭清除”的 Key 策略；后端仅在单次请求使用 Key，并完成日志、异常与响应脱敏测试。
- 以两个浏览器客户端完成最小实时连接探针，验证连接、消息顺序、主动退出、刷新离开和公网代理兼容性；探针只证明架构可行，不提前实现完整聊天产品。
- 建立设计 token、全局字体/颜色/间距/形状基础和 reduced-motion 基线，使后续页面共享同一视觉系统。

**Dependencies**

- Pre-execution Architecture Confirmation 已完成。
- 部署环境允许的长连接、进程模型和环境变量方式已知。
- OpenAI 与 Anthropic 各有一个可用于验收的有效测试 Key；测试不得保存 Key。

**Key areas/files**

- `frontend/` - Next.js PC Web、标签页状态与设计系统基础。
- `backend/` - FastAPI API、Provider 适配、实时连接入口与脱敏边界。
- `design-assets/vibechat-tokens-v1.json` - 已批准 token 的实现事实源。
- 环境配置、API 契约与测试区域 - 固化前后端边界和可复现验证。

**Acceptance evidence**

- 前后端构建、静态检查和基础测试通过；本地启动命令可复现。
- 两个 Provider 分别留下成功连通证据；无效 Key 均显示配置错误并阻止继续。
- 自动化或可复现检查证明前端刷新后 Key 仍可用、关闭标签页后不可恢复；后端日志、文件、错误响应和进程外存储中均无完整或可恢复 Key。
- 两个独立客户端在目标部署拓扑完成实时探针；刷新或退出后服务端观察到离开，且消息顺序稳定。
- UI-001 的 1440px 截图覆盖未配置、测试中、失败和成功状态；键盘焦点和 reduced-motion 基线可验证。

**Non-goals**

- 不实现完整情绪分析、匹配算法、正式聊天或 AI 模拟参与者。
- 不引入账号、长期数据库、聊天历史、埋点或移动端布局。

**Status**

- Not started

---

## Phase 2: 情绪理解与真人匹配安全闸门

**Goal**

- 将用户表达可靠转成受约束的情绪画像，并在任何真人候选产生前落实风险限制和用户控制。

**User-visible result**

- 用户输入 1–500 字符并选择单人或聊天室后，可看到符合 UI-002 的情绪理解结果；平稳状态可选承载余量，强烈负面不被追问，明确危机进入 UI-008 安全页。

**Scope**

- 完成 UI-001 起始表达与匹配形态选择，包括字符边界、重复提交阻止、处理中、运行中 AI 错误和“重新表达”清除。
- 实现 AI-001 的双 Provider 结构化分析合同、枚举/数值校验、低置信度措辞和缺字段失败；LLM 不接触候选池或最终配对决策。
- 完成 UI-002 情绪理解、展开详情、立即匹配/AI 预聊入口和 FR-010 条件式承载余量；此阶段 AI 预聊入口可见但在 Phase 5 前不得伪装为可完成能力。
- 实现风险 0/1/2 的确定性安全闸门：风险 1 采用零承载和低压力真人路径；风险 2 禁止加入任何真人等待池，并展示现实求助与 AI 陪伴入口。
- 落实初始文本、画像和选择的标签页生命周期，以及对外响应最小披露。

**Dependencies**

- Phase 1。
- 情绪画像合同、风险样例和 Provider 模型配置已按 Product Spec 固化。

**Key areas/files**

- 前端起始表达、情绪理解和安全限制视图。
- 后端情绪分析编排、结构校验、风险闸门与会话状态区域。
- `design-assets/ui-001-api-config-desktop-v1.svg`、`ui-002-emotion-understanding-desktop-v2.svg`、`ui-008-safety-desktop-v1.svg` - 页面视觉基准。

**Acceptance evidence**

- FR-001 的空值、1、500、501 字符边界测试，以及重复提交和重新表达清除测试通过。
- 两个 Provider 对代表性输入均返回完整可解析画像；缺字段、超时和运行错误原位停止，不产生假结果或继续匹配。
- 风险 0/1/2 对照矩阵通过：平稳状态可选且可跳过承载余量；强烈负面不追问且承载上限为 0；危机样例不会出现在任何真人候选或等待池。
- UI-001、UI-002、UI-008 的 1440px 状态截图与设计稿对照；键盘顺序、可见焦点、状态播报和非颜色单一传达通过检查。
- 接口响应和日志审计证明不向其他参与者暴露原始输入、画像分数或 Key。

**Non-goals**

- 不实现 AI 预聊、AI 陪伴或演示模拟用户的消息生成。
- 不实现完整候选评分或实时聊天。

**Status**

- Not started

---

## Phase 3: 确定性匹配引擎与诚实等待体验

**Goal**

- 完整实现可重复验证的 1v1/聊天室承载匹配，并让用户在真实候选不足时始终拥有明确选择。

**User-visible result**

- 用户可按已选形态进入 UI-004 搜索；真实候选满足规则时获得不泄露隐私的结果，8 秒无合格候选时可继续等待、主动切换形态、进入 AI 陪伴或退出。

**Scope**

- 实现 1v1 与房间的全部硬过滤、六项评分、55 分阈值、两位小数、稳定排序和并列规则；匹配代码不读取产品化标签，也不调用 LLM 决定候选。
- 建立等待池、房间候选、画像过期、原子录取和容量约束，防止同一用户重复匹配或第 5 人进入房间。
- 完成 UI-004 搜索、成功、停止和 8 秒空候选状态；切换形态必须由用户主动操作，继续等待时兜底选项持续可用。
- 生成只基于允许公开维度的匹配理由；若使用 LLM 润色，只能在确定性结果产生后处理去标识化输入，失败不得改变匹配结果或泄露候选数据。
- 提供确定性模拟候选工具或测试夹具，用于算法验收，不在正常模式中冒充真人。

**Dependencies**

- Phase 2 的画像合同与风险闸门。
- Architecture 已确认等待池/房间状态的并发所有权与原子更新方式。

**Key areas/files**

- 后端领域模型、匹配引擎、等待池和房间协调区域。
- 前端匹配/等待状态与兜底操作区域。
- `design-assets/ui-004-no-match-desktop-v1.svg` - 等待与空候选视觉基准。

**Acceptance evidence**

- Product Spec 的八项“算法验收矩阵”全部自动化通过，并记录过滤原因、分项分数、总分和稳定排序；重复运行结果一致。
- 并发测试证明用户不会进入两个会话、房间不会超过 4 人、失效/满员/结束房间不可录取。
- 真实计时证据证明低于阈值或无候选时 8 秒后出现全部兜底；未点击时形态不变，离开后不再是候选。
- 推荐理由隐私测试证明不含他人原始文本、具体分数、经历或身份字段。
- UI-004 的搜索、空候选、继续等待、切换、成功和退出截图通过设计对照；界面没有假候选、假人数或假进度。

**Non-goals**

- 不降低 55 分阈值以制造成功。
- 不实现长期推荐、历史偏好或后台匹配。
- 不在本阶段完成正式消息收发或 AI 兜底内容生成。

**Status**

- Not started

---

## Phase 4: 1v1 与任务型聊天室实时闭环

**Goal**

- 将真实匹配结果接入匿名、临时、可退出的实时聊天，完成比赛最关键的双客户端与多人闭环。

**User-visible result**

- 两个真人客户端可进入 1v1 并双向收发消息；2–4 人可进入三类任务型聊天室，看到房间说明、历史共享规则、成员变化和本轮消息。

**Scope**

- 为每轮匹配生成不可编辑且重新匹配会变化的匿名昵称与声纹种子；身份不映射真实人口属性。
- 实现 UI-005 三类房间说明、单人等候、2 人自动开聊、第 3/4 人中途加入、满员/失效和历史共享明示。
- 实现 UI-006 的 1v1/房间实时消息、1–500 字符边界、发送中/成功/失败、时间顺序、成员加入/离开和系统状态消息。
- 落实 1v1 与房间不同的结束和删除语义，以及刷新等同退出、不重连、不恢复；重新匹配复用画像但结束旧会话并生成新身份。
- 正常模式只允许已连接真人进入；AI 参与者通道在 Phase 5 前保持不可用且不可伪造。

**Dependencies**

- Phase 3。
- Phase 1 的实时通信探针已在最终部署拓扑中通过。

**Key areas/files**

- 后端会话、房间、消息、presence 与清理生命周期区域。
- 前端房间进入、聊天阅读平面、消息编辑器和会话状态区域。
- `design-assets/ui-005-room-entry-desktop-v1.svg`、`ui-006-chat-desktop-v1.svg` - 房间与聊天视觉基准。

**Acceptance evidence**

- 两个独立真人客户端完成 1v1 双向收发；一方离开后双方不能继续发送，留下者退出后历史不可恢复。
- 四个独立客户端完成房间 1→2→3→4 人流程；第二人触发开聊，第 3/4 人看到完整本轮历史，原成员看到加入提示，第 5 人被拒绝。
- 房间最后一人离开后消息立即不可读；刷新产生与显式退出一致的服务端状态且页面回到起始流程。
- 消息 1/500/501 字符、发送失败、乱序/重复防护和清理生命周期测试通过。
- UI-005、UI-006 的关键状态 1440px 截图、键盘操作、焦点、状态播报、长文本与浏览器缩放检查通过。

**Non-goals**

- 不提供断线重连、历史导出、房间重入、好友关系、举报或管理后台。
- 不实现房间 AI 主持、自动总结或长期消息存储。

**Status**

- Not started

---

## Phase 5: AI 预聊、陪伴与披露式演示模式

**Goal**

- 补齐用户主动选择的 AI 支路，同时严格隔离真人、AI 陪伴和演示模拟参与者身份与权限。

**User-visible result**

- 用户可完成最多 3 轮 AI 预聊后回到原匹配形态；无匹配或安全页可进入清楚披露的 AI 陪伴；主动确认演示模式后可用显著标识的 AI 模拟用户完成演示。

**Scope**

- 实现 UI-003：每轮至多一个低压力问题、任意轮提前结束、第 3 轮强制收敛、形态保持、强烈负面停止追问和错误原位停止。
- 预聊结束后以同一画像合同整体更新状态，并重新经过风险闸门和承载限制；不得只修改前端展示或绕过真人匹配安全规则。
- 实现 UI-007 AI 陪伴的正常、生成中和失败状态；从无匹配与安全页进入时保留来源语义，不把 AI 描述为真人、专业服务或唯一帮助。
- 实现需用户主动确认的演示模式；AI 模拟用户计入 2–4 人容量，使用结构不同的声纹种子，并在身份和每条消息持续显示“AI 模拟用户”。
- 隔离 AI 参与者与真人候选池；额外模型调用只发生在用户明确触发后，使用当前标签页 Key，失败不生成假消息。

**Dependencies**

- Phase 4。
- Phase 2 的风险闸门可对预聊更新后的画像重复执行。

**Key areas/files**

- 前端预聊、AI 陪伴、演示模式确认与 AI 身份组件。
- 后端 AI 编排、上下文边界、参与者类型和调用授权区域。
- `design-assets/ui-003-prechat-desktop-v1.svg`、`ui-007-ai-companion-desktop-v1.svg` 及 AI 模拟身份状态资产。

**Acceptance evidence**

- 预聊 1/2/3 轮、提前结束、第 3 轮强制收敛、形态不变、强烈负面停止和调用失败测试通过。
- 预聊更新后的危机样例被真人匹配闸门拦截；未回答承载问题不会被推断为高承载。
- AI 陪伴从无匹配和安全页均可进入；AI 不可用时安全页的三类现实下一步仍存在。
- 正常模式零 AI 参与者；演示模式必须先确认额外调用，AI 计入房间人数且所有可见位置持续披露身份。
- UI-003、UI-007 及 AI 模拟聊天的 1440px 状态截图和可访问性检查通过。

**Non-goals**

- 不实现未披露 AI、房间主持、自动规则提醒、退出总结或外部救援动作。
- 不让 AI 决定最终匹配、自动切换形态或代用户进入真人会话。

**Status**

- Not started

---

## Phase 6: 设计收口、全链路验收与公网候选版

**Goal**

- 将所有功能整合为符合已批准 PC 设计、可访问、可审计且能稳定公开演示的发布候选版。

**User-visible result**

- 用户可从配置、表达、理解、预聊/立即匹配、等待、1v1/房间聊天、无匹配、AI 陪伴到安全限制连续完成全部路径，视觉和状态行为与最终设计一致。

**Scope**

- 按最终批准的 PC overview、state atlas、组件表和 tokens 完成全页面视觉对照；补齐 hover/focus/active/disabled/loading/error/empty/safety 状态。
- 完成键盘、屏幕阅读器状态播报、对比度、浏览器缩放、系统大字体、500 字符长文本、长匿名昵称和 reduced-motion 验收。
- 执行核心路径、失败路径、隐私/Key 审计、算法矩阵、多人并发和公网部署回归；移除测试夹具从正常模式可达的入口。
- 完成项目 README：环境变量、OpenAI/Anthropic 模型配置、启动、测试、部署、演示模式披露和已知 P0 边界。
- 准备但不代替 release-builder 执行比赛交付清单所需的线上地址、3–6 分钟演示脚本/证据和 100 字内产品介绍。

**Dependencies**

- Phase 1–5。
- 用户已明确批准 `Design-Coverage.md` 中 Final review 检查点。

**Key areas/files**

- 全部前后端核心路径与测试套件。
- `design-assets/vibechat-pc-overview-v1.png`、`vibechat-pc-state-atlas-v1.png`、`vibechat-component-states-v1.png` - 最终视觉与状态基准。
- 项目运行/部署 README 与验收证据目录。

**Acceptance evidence**

- 前后端生产构建、静态检查、单元/集成/E2E 测试在最终代码上通过。
- FR-001–FR-011、AI-001–AI-003、NFR-001–NFR-006 的覆盖矩阵全部有新鲜证据，无旧输出代替。
- 公网环境完成双 Provider、1v1 双客户端、2–4 人房间、8 秒无匹配、AI 预聊、AI 陪伴、演示模拟、运行中 LLM 错误和明确危机路径演示。
- 自动化秘密扫描与人工日志/响应/临时存储审计均未发现 API Key、情绪原文、预聊原文或聊天正文的违规持久化。
- 1440px 全页面与状态截图通过最终设计对照；可访问性检查无阻塞问题。
- 新独立 Review Report 为 PASS，质量门禁允许完成；若为 WARN/BLOCK，记录原因且不得宣称 Goal 完成。

**Non-goals**

- 不在本阶段新增产品范围、移动端、长期持久化、治理后台或增长埋点。
- 不自动执行不可逆发布；正式发布、提交或对外部署由 release-builder 在用户授权范围内处理。

**Status**

- Not started

---

## Requirements Coverage

| Requirement | Covered by Phase | Evidence expected |
|---|---|---|
| FR-001 情绪文本输入 | Phase 2, 6 | 字符边界、提交状态、重新表达清除、E2E |
| FR-002 情绪理解卡片 | Phase 2, 6 | 结构化展示、低置信度、无字段编辑、视觉对照 |
| FR-003 匹配形态选择 | Phase 2, 3, 6 | 两类入口、形态保持、主动切换测试 |
| FR-004 情绪驱动匹配 | Phase 3, 6 | 完整算法矩阵、稳定排序、隐私理由、E2E |
| FR-005 房间进入说明 | Phase 4, 6 | 三类房间、人数/规则/历史说明、状态截图 |
| FR-006 匿名文本聊天 | Phase 4, 6 | 双客户端、2–4 人、消息边界、生命周期测试 |
| FR-007 无匹配兜底 | Phase 3, 5, 6 | 8 秒计时、四类选项、AI 陪伴入口 |
| FR-008 风险识别与限制 | Phase 2, 5, 6 | 风险矩阵、预聊再评估、安全页与现实出口 |
| FR-009 退出与重新匹配 | Phase 3, 4, 6 | 等待/聊天退出、刷新离开、身份更新与清理 |
| FR-010 条件式承载余量 | Phase 2, 5, 6 | 平稳可选、强负面隐藏、危机阻断 |
| FR-011 临时匿名会话与 Key | Phase 1, 2, 6 | 无登录、连通测试、标签页生命周期、秘密审计 |
| AI-001 初始情绪分析 | Phase 2, 6 | 双 Provider、合同校验、失败停止、差异样例 |
| AI-002 轻量预聊 | Phase 5, 6 | 最多三轮、提前结束、强制收敛、形态保持 |
| AI-003 陪伴与演示模拟 | Phase 5, 6 | 身份披露、确认、容量计数、失败行为 |
| NFR-001 技术栈与公网交付 | Phase 1, 6 | Next.js/FastAPI 构建、API 链路、公网演示 |
| NFR-002 双 LLM 标准适配 | Phase 1, 2, 5, 6 | 两适配器验证、部署模型配置、README |
| NFR-003 稳定演示与降级 | Phase 1–6 | 连通/运行错误、无匹配、聊天互通、全链路回归 |
| NFR-004 匿名与最小披露 | Phase 2–6 | 响应审计、临时身份、隐私与视觉检查 |
| NFR-005 可理解状态 | Phase 1–6 | 异步状态矩阵、可恢复动作、状态截图 |
| NFR-006 Key 临时性与保密 | Phase 1, 2, 5, 6 | 刷新/关闭测试、日志/存储/错误/扫描审计 |

## Risk Checks

| Risk | Validate by | Phase | Evidence |
|---|---|---|---|
| 公网代理或平台不支持选定实时协议 | 两客户端部署探针验证连接、消息、退出和刷新 | Phase 1 | 公网运行日志与复现步骤 |
| 多实例导致等待池、房间和消息状态分裂 | 在 Architecture 锁定实例模型；按目标拓扑做并发探针 | Pre-execution / Phase 1 | ADR、部署拓扑与并发结果 |
| API Key 被日志、异常或持久化泄漏 | 标签页生命周期测试、后端脱敏测试、秘密扫描 | Phase 1，Phase 6 回归 | 测试结果和审计记录 |
| 双 Provider 结构化输出行为不一致 | 同一合同的真实调用、缺字段和异常样例 | Phase 1–2 | 两适配器合同测试 |
| LLM 风险判断漏检导致危机用户进入真人池 | 固定危机样例、保守解析失败策略、入池不变量测试 | Phase 2，Phase 5 回归 | 风险矩阵与候选池断言 |
| 匹配算法实现偏离已确认矩阵 | 分项单元测试、属性测试和重复排序测试 | Phase 3 | 八项算法矩阵及边界证据 |
| 并发录取造成重复配对或房间超员 | 并发加入、离开与状态失效测试 | Phase 3–4 | 原子性和容量测试结果 |
| 刷新/断开未及时清理临时状态 | 主动刷新、异常断开、最后成员离开测试 | Phase 1，Phase 4 | presence 与清理日志 |
| AI 模拟用户混入正常真人模式 | 参与者类型隔离、模式授权和 UI 披露测试 | Phase 5 | 正常模式零 AI 断言与截图 |
| 沉浸视觉损害可读性或可访问性 | 1440px 对照、缩放/大字体/键盘/读屏/reduced-motion 检查 | Phase 6 | 视觉 QA 与可访问性记录 |
| 单日交付范围过大 | 每 Phase 独立验收，优先保证 Phase 1–4 的真人主闭环，再完成已确认 AI 支路 | 全程 | Phase 状态与新鲜验收证据 |

## Technical Stack

| Layer | Technology | Version / source status | Reason |
|---|---|---|---|
| PC Web | Next.js | Product Spec confirmed；具体版本由 Architecture/脚手架锁定 | 硬性技术栈，承载 UI-001–UI-008 |
| API / realtime backend | FastAPI | Product Spec confirmed；具体版本由 Architecture/脚手架锁定 | 硬性技术栈，承载 AI 编排、确定性匹配与实时会话 |
| LLM provider | OpenAI standard interface | Product Spec confirmed；模型由部署配置锁定 | 必须支持的用户 Key Provider |
| LLM provider | Anthropic standard interface | Product Spec confirmed；模型由部署配置锁定 | 必须支持的用户 Key Provider |
| Realtime transport | Architecture decision required | Unconfirmed | 必须支持双向消息、presence、离开/刷新和公网代理 |
| Ephemeral shared state | Architecture decision required | Unconfirmed | 等待池、房间、消息和原子录取需与部署实例模型一致 |
| Design system | VibeChat tokens + approved SVG/PNG assets | `design-assets/` v1，Final review pending | 保持 PC 视觉、组件和状态一致 |
| Test stack | Framework-conventional tools | To be locked with scaffold | 需要前后端单元、集成、E2E、并发与秘密审计证据 |
| Deployment | Public frontend + backend | Target platform unconfirmed | 比赛硬性要求公网可演示，且会约束实时协议与实例模型 |

## Data Model

P0 不创建长期用户账号或聊天历史。下列对象均为临时运行时或浏览器标签页对象；具体所有权由 Architecture 确认。

| Entity / table / store | First introduced | Purpose |
|---|---|---|
| `TabSession` | Phase 1 | 浏览器标签页内保存 Provider、Key 和当前流程状态；关闭标签页即清除 |
| `ProviderConfig` | Phase 1 | 部署侧保存模型等非用户高级配置，不包含用户 Key |
| `EmotionProfile` | Phase 2 | 保存当前标签页的结构化情绪状态、风险和匹配输入 |
| `MatchIntent` | Phase 2 | 保存用户明确选择的 1v1/聊天室形态及授权状态 |
| `WaitingEntry` | Phase 3 | 表示在线候选、入池时间、画像版本和等待状态 |
| `Room` | Phase 3 | 表示三类任务房、容量、成员结构、状态和创建时间 |
| `MatchDecision` | Phase 3 | 保存临时过滤/分项/排序结果及允许公开的解释输入；不向其他用户暴露 |
| `AnonymousIdentity` | Phase 4 | 每轮随机昵称、声纹种子和参与者类型，重新匹配时更新 |
| `Conversation` | Phase 4 | 1v1 或房间本轮会话、成员、状态与生命周期 |
| `Message` | Phase 4 | 本轮临时消息、顺序和发送状态；按会话结束规则删除 |
| `Presence` | Phase 4 | 实时连接、加入/离开与刷新退出状态 |
| `PrechatTurn` | Phase 5 | 当前标签页最多三轮的临时 AI 预聊内容 |
| `AIInvocationConsent` | Phase 5 | 记录用户对演示模式额外调用的当前会话确认，不跨会话保存 |

禁止建立持久化 API Key、情绪原文、预聊原文、聊天正文、长期身份、好友关系或历史画像存储。

## Execution Rules

- dev-builder 一次只实现一个 Phase；每个 Phase 开始前由 goal-creator 创建对应 Goal，并读取当前 Architecture 与上游事实文档。
- Phase 1 前必须完成 Architecture Confirmation；若部署拓扑、实时协议或状态所有权变化，由 dev-planner 只更新受影响的未完成 Phase。
- 每个 Phase 结束时项目必须可运行，并从最终代码产生该 Phase 列出的新鲜证据；旧测试输出、实现者口头说明或设计稿本身不算实现证据。
- 任何 AI 输出先做合同校验，任何真人入池动作先经过确定性风险闸门；不得用 LLM 替代候选过滤、评分、排序或最终选择。
- 正常模式不得用测试夹具、假候选或 AI 参与者制造成功；演示模式必须经过用户确认并持续披露 AI 身份。
- 不记录 API Key、情绪原文、预聊原文或聊天正文；验证与调试输出使用合成、去标识化数据。
- 所有 UI Phase 以 PC 1440 为验收目标，同时保留键盘、缩放、大字体、状态播报和 reduced-motion 能力；平板和手机不属于 P0。
- 代码、配置或受控文档变更声称完成前，必须生成新的独立 Review Report，并由 quality-gates 对完成事件作出 ALLOW/WARN/BLOCK 决定。
- Phase 状态只能在验收证据完整后从 Not started 更新为 Completed；发现规划错误时记录事实并请求 dev-planner 更新，不能在实现中静默扩大产品范围。
- 正式公网发布、仓库提交、演示视频和比赛提交属于 release-builder 范围，必须在用户授权后执行。
