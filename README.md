# all_buiding_plan

`all_buiding_plan` 是一套面向 Vibe Coding / Agentic Coding 的产品开发流程配置集合。它的核心目标不是让 AI 只按单条指令写代码，而是把产品开发拆成可追踪、可验证、可审查、可进化的文档驱动流程：人负责目标、判断和验收，AI 负责规划、执行、验证和迭代。

当前仓库重点包含 `all_buiding_plan_5.0`，并已在项目根目录补齐一套可被当前项目使用的运行态配置：

- `.agents/`：项目本地 Skill 源。
- `.codex/skills/`：Skill 兼容镜像。
- `.codex/agents/`：组件 agent metadata。
- `.codex/hooks/`：流程 hook contract。
- `.codex/gates/`：quality gates 配置和结果目录。
- `.codex/evolution/`：自进化 signal / proposal / accepted 队列。
- `AGENTS.md`：当前项目的顶层运行规则。

## 背景

传统 vibe coding 往往依赖用户不断拆小指令、逐步催 AI 写代码。这套 5.0 流程改为以 Goal 和文档事实源驱动：

1. 先把需求问清楚。
2. 再把视觉和交互方向问清楚。
3. 把设计、架构和开发计划写成稳定文档。
4. 每次执行前创建可验收的 Goal。
5. 实现后必须经过独立审查和质量门禁。
6. 真实失败会进入 evolution 队列，确认后再沉淀为规则。

这套方法的核心是：**文档承接上下文，Goal 驱动执行循环，Review 和 Gate 阻止虚假完成，Evolution 从真实失败里长出规则。**

## 目录结构

```text
.
├── AGENTS.md
├── README.md
├── .agents/
├── .codex/
│   ├── agent.md
│   ├── agents/
│   ├── skills/
│   ├── hooks/
│   ├── gates/
│   ├── goals/
│   ├── reviews/
│   └── evolution/
├── all_buiding_plan_4.0/
├── all_buiding_plan_5.0/
├── addyosmani_agent-skills/
├── mattpocock_skills/
└── taste-skill/
```

### `all_buiding_plan_5.0/`

5.0 的源配置包。这里保留组件原始 Skill、设计文档、脚本、参考模板和流程介绍，不建议直接修改作为运行态状态。

主要文件：

- `vibe_coding_流程介绍.md`：5.0 方法论说明。
- `vibe_coding_VibeCut案例.md`：用 VibeCut 视频剪辑 Agent 演示完整流程。
- `prompt.txt`：GPT-5.5 prompt 设计指南。
- 15 个组件目录：每个目录包含 `SKILL.md`、`DESIGN.md`，部分组件包含 `scripts/`、`references/`、`templates/`。

### `.agents/`

项目本地 Skill 源目录。当前已从 `all_buiding_plan_5.0/` 安装 15 个组件。每个组件目录至少包含：

- `SKILL.md`：实际使用规则。
- `DESIGN.md`：组件设计说明。
- `agents/openai.yaml`：展示名、短描述和默认调用 prompt。

### `.codex/skills/`

`.agents/` 的兼容镜像。保留这一份是为了兼容只扫描 `.codex` 目录的 Agent / Codex 配置约定。

### `.codex/agents/`

每个组件的 agent metadata，格式来自各组件的 `agents/openai.yaml`。

### `.codex/hooks/`

这里不是伪装成已验证的平台自动 hook，而是明确记录当前项目的 hook contract：

- `session-start.md`：会话开始时检查项目事实文档和 evolution 队列。
- `post-change.md`：代码、配置或核心文档变化后要求验证和独立审查。
- `pre-completion.md`：完成前检查 Goal、证据、Review 和 Gate。
- `pre-release.md`：发布前检查授权、构建、隐私审计、冒烟测试和回退方案。

### `.codex/gates/`

质量门禁目录：

- `quality-gates.md`：门禁规则。
- `results/`：后续存放具体 Gate Result。

初始 Gate 包括：

- `change-requires-review`
- `commit-validation`
- `goal-completion`
- `release-readiness`
- `evolution-signal`
- `session-evolution-check`
- `skill-prompt-guideline`

### `.codex/evolution/`

自进化运行目录：

- `signals/`：真实失败、用户纠正、审查反馈等原始 signal。
- `proposals/`：evolution-manager 生成但尚未确认的规则或流程修改建议。
- `accepted/`：用户确认后的治理变更记录。

重要原则：**Evolution Signal 不是普通记忆。未经用户确认，evolution-manager 不能修改正式规则、Skill、Hook 或文档协议。**

### `.codex/goals/`

存放由 `goal-creator` 生成的持久 Goal 文件。每个 Goal 应包含：

- Outcome
- Scope
- Non-goals
- Acceptance Criteria
- Required Evidence
- Autonomy
- Stop Rules

### `.codex/reviews/`

存放由 `independent-reviewer` 生成的独立审查报告。审查结论只能是：

- `PASS`
- `FAIL`
- `BLOCKED`

Reviewer 不参与实现，不能审查自己刚修改过的内容。

## 5.0 组件清单

当前运行态已安装 15 个组件。

### 11 个核心 Skill

| 组件 | 职责 |
|---|---|
| `product-spec-builder` | 把模糊产品想法持续追问成可开发、可验收的 Product Spec |
| `design-brief-builder` | 把视觉偏好、参考和产品气质转成 Design Brief |
| `design-maker` | 基于 Product Spec 和 Design Brief 产出高保真原型和设计覆盖证明 |
| `architecture-builder` | 明确模块边界、数据流、接口契约、运行时和 ADR |
| `dev-planner` | 把稳定需求拆成可独立验收的开发 Phase |
| `goal-creator` | 把当前任务或 Phase 转成可执行、可验证、可停止的 Goal |
| `dev-builder` | 按 Goal 或 Phase 实现代码、运行验证并整理证据 |
| `bug-fixer` | 复现、定位、修复 bug，并提供回归验证 |
| `release-builder` | 处理隐私审计、构建、打包、发布和回退 |
| `skill-builder` | 创建、更新和验证可复用 Skill |
| `evolution-manager` | 从真实失败和用户纠正中提炼可审计的改进提案 |

### 4 个基础组件

| 组件 | 职责 |
|---|---|
| `main-controller` | 判断项目状态、路由 Skill、调度 Goal、合并结果 |
| `independent-reviewer` | 使用干净上下文做独立验收 |
| `quality-gates` | 对可机械判断的完成、提交、发布和停止事件做门禁 |
| `document-contracts` | 定义共享文档结构、语义 owner、读写权限和更新规则 |

## 主流程

标准 0 到 1 产品开发流程：

```text
模糊想法
  ↓
Product Spec Builder
  ↓
Product-Spec.md
  ↓
Design Brief Builder
  ↓
Design-Brief.md
  ↓
Design Maker / 外部设计工具
  ↓
设计稿 + Design-Coverage.md
  ↓
Architecture Builder（按需）
  ↓
ARCHITECTURE.md / ADR
  ↓
Dev Planner
  ↓
DEV-PLAN.md
  ↓
Goal Creator
  ↓
Goal
  ↓
Dev Builder
  ↓
实现 + 验证证据
  ↓
Independent Reviewer
  ↓
Review Report
  ↓
Quality Gates
  ↓
完成 / 修复 / 发布 / 进化
```

## 文档事实源

这套流程不依赖长聊天记录硬撑上下文，而是依赖项目文档承接事实。

| 文档 | Owner | 用途 |
|---|---|---|
| `Product-Spec.md` | `product-spec-builder` | 产品行为、用户、范围、权限、AI 自主度、验收标准 |
| `Product-Spec-CHANGELOG.md` | `product-spec-builder` | 需求变更记录 |
| `Design-Brief.md` | `design-brief-builder` | 视觉方向、设计系统、布局气质、状态和反参考 |
| `Design-Coverage.md` | `design-maker` | 需求到设计资产的覆盖关系 |
| `ARCHITECTURE.md` | `architecture-builder` | 模块边界、接口、数据流、运行时和信任边界 |
| `DEV-PLAN.md` | `dev-planner` | Phase 顺序、依赖、每阶段验收证据 |
| `.codex/goals/*.md` | `goal-creator` | 单次执行目标、范围、验收、证据和停止规则 |
| `.codex/reviews/*.md` | `independent-reviewer` | 独立 PASS / FAIL / BLOCKED 结论 |
| `.codex/gates/results/*.md` | `quality-gates` | allow / warn / block 机械门禁结果 |
| `.codex/evolution/signals/*.md` | `evolution-manager` | 真实失败或用户纠正原始证据 |

## 使用方式

### 1. 新产品从需求开始

在 Codex 中输入类似：

```text
Use $product-spec-builder，我想做一个本地视频剪辑 Agent，帮我把需求问清楚。
```

它应该先读取项目上下文，再一次只问一个高影响问题，直到 Product Spec 达到可确认状态。

### 2. 需求稳定后进入设计

```text
Use $design-brief-builder，基于 Product-Spec.md 帮我确定设计方向。
```

Design Brief 不负责写代码，也不负责凭空新增功能。

### 3. 生成开发计划

```text
Use $dev-planner，基于 Product Spec、Design Brief 和现有代码生成 DEV-PLAN.md。
```

每个 Phase 必须能独立运行、观察或验收，不能只是内部代码堆积。

### 4. 执行前先创建 Goal

```text
Use $goal-creator，把 DEV-PLAN.md 的第一个 Phase 写成可执行 Goal。
```

Goal 应该让未参与前文的执行 Agent 也能判断要做什么、不能做什么、如何验收、何时停止。

### 5. 实现和审查

```text
Use $dev-builder，执行当前 Goal，并提供验证证据。
```

实现完成后：

```text
Use $independent-reviewer，基于 Goal 和最终代码做独立审查。
Use $quality-gates，判断当前 Goal 是否允许完成。
```

只有 Review 和 Gate 支持完成时，才可以声明完成。

## VibeCut 案例

`all_buiding_plan_5.0/vibe_coding_VibeCut案例.md` 展示了完整案例：从一句“我要做一个视频剪辑 Agent”，经过需求收集、设计规范、高保真原型、开发计划、Goal 执行、审查、迭代，最终得到 VibeCut。

这个案例对应的核心经验：

- 不要把 AI 能力拆成太多死工具。
- 流程要清楚，但执行细节要给模型足够空间。
- 文档负责承接上下文。
- 一个 session 尽量只做一个功能。
- 每次关键变更都同步 Product Spec、Design Brief、Dev Plan 或 Change Log。
- 规则从真实失败里长出来，不提前堆规则。

## 当前安装状态

本项目已完成以下运行态补齐：

- `AGENTS.md` 已创建。
- `.agents/` 已安装 15 个组件。
- `.codex/skills/` 已安装 15 个组件镜像。
- `.codex/agents/` 已安装 15 个 agent yaml。
- `.codex/hooks/` 已创建 4 个 hook contract。
- `.codex/gates/` 已创建 quality gates 合同。
- `.codex/evolution/` 已创建 signal/proposal/accepted 队列。
- `.codex/goals/` 和 `.codex/reviews/` 已创建 README。

## 验证记录

已做过的本地检查：

- `.agents`：15 个组件目录，15 个 `SKILL.md`。
- `.codex/skills`：15 个组件目录。
- `.codex/agents`：15 个 yaml。
- `.codex/hooks`：4 个 hook contract。
- `.codex/evolution`：3 个队列目录。
- Python 脚本语法检查：18 个 `.py` 文件通过 `python -m py_compile`。

PowerShell 启动时可能出现 `Set-PSReadLineOption` 相关 warning，这是当前机器 profile 的非致命噪声，不影响项目文件和验证结果。

## 维护原则

- `all_buiding_plan_5.0/` 是源包，尽量保持可追溯。
- `.agents/` 和 `.codex/skills/` 是当前项目运行态，可按需要从源包重新同步。
- 不要让 Goal 变成第二份 Product Spec。
- 不要让 Review Report 替代测试或构建证据。
- 不要让 Quality Gates 替代语义审查。
- 不要让 Evolution 变成普通记忆系统。
- 任何正式规则进化都必须有真实失败或明确用户纠正作为证据，并经过用户确认。

## Git

本仓库用于保存当前 all_buiding_plan 配置、5.0 源包、运行态镜像和相关参考材料。提交前建议至少检查：

```powershell
git status --short
```

如需重新验证 Python 脚本语法：

```powershell
Get-ChildItem -Recurse -Filter *.py .agents,.codex\skills | ForEach-Object {
  python -m py_compile $_.FullName
}
```
# VibeChat 本地发布候选版

VibeChat 是一个临时、匿名、以确定性安全与承载规则驱动匹配的情绪对话 Web 应用。用户自带 OpenAI 或 Anthropic Key；Key 只保留在当前标签页，服务端只在单次 AI 请求期间使用。

## 当前能力

- 1–500 字情绪表达、结构化情绪画像、风险 0/1/2 确定性安全闸门。
- 固定硬过滤、六项评分、55 分阈值、稳定并列规则的 1v1/任务房匹配。
- 8 秒无候选后的继续等待、主动切换、AI 陪伴或退出。
- 临时匿名身份、1v1 与 2–4 人房间 WSS 消息、顺序/去重、历史共享和退出清理。
- 最多三轮 AI 预聊、明确披露的 AI 陪伴，以及需主动确认的“AI 模拟用户”演示消息。

## 本地启动（不使用 Docker）

后端：

```powershell
cd backend
uv sync
uv run uvicorn app.main:app --host 127.0.0.1 --port 8000
```

前端（另一个终端）：

```powershell
cd frontend
npm ci
$env:NEXT_PUBLIC_API_BASE_URL = "http://127.0.0.1:8000"
npm run dev -- --hostname 127.0.0.1 --port 3000
```

打开 `http://127.0.0.1:3000`。在页面选择 OpenAI/Anthropic 协议，并填写 Base URL、API Key、Model。Base URL 支持包含或省略末尾 `/v1`；仓库不包含 Key。

## 最小验证

```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -q

cd ..\frontend
npm test
npm run typecheck
npm run lint
npm run build
```

## P0 边界

- 单 FastAPI 实例、单 SQLite 文件；不得部署多副本或多 worker。
- 不支持账号、历史恢复、重连、导出、举报后台、长期画像或消息持久化。
- 刷新与关闭页面视为离开；房间最后一人离开、1v1 双方离开后删除本轮消息。
- 正常模式没有 AI 参与者。演示 AI 必须先确认额外调用，并在消息处持续标注“AI 模拟用户”。
- Docker 文件仅为候选配置；当前按用户决定未使用或验收。

详细验收状态见 `docs/acceptance-matrix.md`，演示步骤见 `docs/demo-script.md`。
