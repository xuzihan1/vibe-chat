# Design Maker 5.0 交付与 Pre-flight 合同

## Design-Coverage.md 格式

```markdown
# Design Coverage: 产品名称

## Design artifact
- Tool: Figma / Pencil / Stitch / Other
- Location: 可访问链接或文件位置
- Status: Working / Complete / Blocked
- Based on: Product-Spec.md 与 Design-Brief.md 版本

## Design tokens
- Colors: token 集合位置
- Typography: token 集合位置
- Spacing: token 集合位置
- Shape and elevation: token 集合位置
- Motion intent: 说明位置

## Approval checkpoints
| Checkpoint | Artifact shown | User decision | Feedback applied to | Status |
|---|---|---|---|---|
| Design direction | Design Read 与参考板 | 用户确认摘要 | Design-Brief.md | Approved |
| Style tile | 色彩、字体、形状、材质样本 | 用户确认摘要 | Tokens | Approved |
| Representative screen | 核心页面链接 | 用户确认摘要 | Components and layout | Approved |
| Components and states | 组件与关键状态链接 | 用户确认摘要 | Component system | Approved |
| Page batch 1 | 页面批次链接 | 用户确认摘要 | Page assets | Approved |
| Responsive behavior | 关键断点链接 | 用户确认摘要 | Responsive variants | Approved |
| Final review | 全局概览和主路径 | 用户明确确认 | Final artifact | Approved |

## Components
| Component | Variants | States | Asset reference | Status |
|---|---|---|---|---|
| Primary button | Primary, Secondary | Default, Hover, Focus, Disabled | 组件链接 | Complete |

## Page coverage
| Page ID | Requirement IDs | User task | Artifact reference | Status |
|---|---|---|---|---|
| UI-001 | FR-001, FR-002 | 完成核心任务 | 页面链接 | Complete |

## State coverage
| Page ID | Required states | Completed states | Artifact reference | Status |
|---|---|---|---|---|
| UI-001 | Default, Loading, Empty, Error | Default, Loading, Empty, Error | 变体链接 | Complete |

## Responsive coverage
| Page ID | Target sizes | Verified sizes | Notes | Status |
|---|---|---|---|---|
| UI-001 | 375, 768, 1440 | 375, 768, 1440 | 无横向溢出 | Complete |

## Visual QA
- [x] 所有屏幕已渲染或截图检查
- [x] 色彩、字体、空间和形状一致
- [x] 无裁切、溢出和不可读内容
- [x] 交互对比度、焦点和触控目标满足要求
- [x] 无未解释的 AI 模板化模式

## Gaps and blockers
- 无；或列出具体缺口、原因、影响和解除条件。
```

## 上下文 Pre-flight

以下检查按产品表面选择，不得全部机械应用。

### 所有产品

- Design Read 与 Brief 一致，三项旋钮落实到实际页面。
- 一个主要设计系统，一个色彩温度，一个主题策略，一个形状规则。
- 颜色、字体、空间和组件使用语义 token，不逐屏手填。
- 卡片、阴影、动效和装饰均有功能或层级理由。
- Loading、Empty、Error、Permission 和 In progress 按实际行为覆盖。
- 真实内容不虚构产品指标、客户、能力和品牌事实。
- 图标风格和描边一致；图片具有统一的艺术方向。
- 文本、按钮、表单、焦点和语义色达到目标可访问性。
- 所有目标断点完成视觉检查，移动端无横向溢出。
- 每一级 Approval checkpoint 都有可见 artifact、用户决定和反馈落点，不使用“默认同意”。

### 营销与品牌表面

- Hero 在首屏表达一个核心价值和一个主要 CTA，不堆叠微文案。
- 避免居中 Hero、三等宽功能卡、AI 紫色渐变、假 logo wall、假产品截图和装饰性滚动提示等默认模式，除非 Brief 明确要求并说明理由。
- 页面 section 不重复同一种布局家族；图片和构图承担真实叙事作用。
- 不使用 Lorem ipsum、Acme、John Doe、空泛 AI 营销词或假精确数字。

### 专业工具与高密度产品

- 不把营销页的大留白和实验布局强加给核心工作区。
- 使用成熟产品设计系统和领域组件，数据密度与扫描效率优先。
- 卡片不是默认容器；表格、时间线、画布和面板有清晰层级与选择状态。
- 数字、状态、筛选、批量操作和键盘路径设计完整。

### 移动产品

- 遵循目标平台导航、返回、手势、系统权限和安全区域习惯。
- 触控目标至少满足平台标准，不能依赖 Hover。
- 键盘弹出、长文本、动态字体和横竖屏行为有明确处理。

### Redesign

- 开始前记录现有品牌 token、信息架构、内容、已验证交互和可访问性成果。
- Preserve 模式先做字体、节奏、色彩、状态和局部结构升级。
- 未经明确批准不改变路由、导航标签、表单字段、法律文案和分析事件。

## Taste 规则的覆盖原则

taste-skill 中的禁令用于修正模型默认偏差，不是脱离上下文的品牌法规。明确品牌资产、官方平台规范和 Product Spec 可以覆盖默认规则，但覆盖原因必须写入 Design Brief 或 QA 记录。

## 确认规则

- 一次只确认一个会改变风格结果的问题，并附设计师推荐。
- 用户反馈立即更新文档和设计系统，不在会话结束后批量回忆。
- 代表屏未 Approved，不展开全部页面。
- 上游 checkpoint 被 Rejected 后，所有依赖它的后续 checkpoint 重新变为 Planned。
- 报告 `Status: Complete` 时，所有 checkpoint 必须 Approved；用户强制提前结束时保持 Working 或 Blocked。
