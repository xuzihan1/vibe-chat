# Design Coverage: VibeChat

## Design artifact

- Tool: Other — SVG design assets with rendered previews
- Location: `design-assets/`
- Status: Working
- Based on: `Product-Spec.md` 2026-06-21-r52 and confirmed `Design-Brief.md`

## Design tokens

- Colors: `design-assets/vibechat-tokens-v1.json`
- Typography: `design-assets/vibechat-tokens-v1.json`
- Spacing: `design-assets/vibechat-tokens-v1.json`
- Shape and elevation: `design-assets/vibechat-tokens-v1.json`
- Motion intent: `design-assets/vibechat-tokens-v1.json`

## Delivery inventory

- Core views: 8
- Reusable component families: 13
- Responsive targets: PC Desktop 1440 only
- Theme: one confirmed dark immersive theme, with a calmer high-contrast safety reading layer

## Approval checkpoints

| Checkpoint | Artifact shown | User decision | Feedback applied to | Status |
|---|---|---|---|---|
| Design direction | `Design-Brief.md` + `design-assets/vibechat-emotional-tides-concept-v1.png` | Confirmed “情绪潮汐”, Material 3 behavior, all recommended A directions | Design Brief and concept asset | Approved |
| Style tile | `design-assets/vibechat-style-tile-v1.svg` + rendered PNG | Approved; user additionally requested centered design | Tokens and layout direction | Approved |
| Representative screen | `design-assets/ui-002-emotion-understanding-desktop-v2.svg` + rendered PNG | Approved after increasing vertical rhythm | Components, centered layout, spacing tokens | Approved |
| Components and states | `design-assets/vibechat-component-states-v1.svg` + rendered PNG | Approved | Component system | Approved |
| Page batch 1 | UI-001 API configuration, UI-003 pre-chat, UI-004 no-match waiting | Approved | Page assets | Approved |
| Page batch 2 | UI-005 room entry, UI-006 chat, UI-007 AI companion, UI-008 safety | Approved | Page assets | Approved |
| Responsive behavior | Scope correction: PC-only; tablet/mobile variants excluded from acceptance | User explicitly removed mobile and tablet scope | Design Brief and coverage targets | Approved |
| Final review | `design-assets/vibechat-pc-overview-v1.png` + `design-assets/vibechat-pc-state-atlas-v1.png` | Pending explicit final confirmation | Final artifact | Awaiting approval |

## Components

| Component | Variants | States | Asset reference | Status |
|---|---|---|---|---|
| Action button | Primary, Secondary, Quiet, Destructive | Default, Hover, Focus, Active, Disabled, Loading | Style tile + component sheet | Complete |
| Emotion input | Initial expression, Pre-chat reply, Message composer | Default, Focus, Filled, Error, Disabled | Representative screen + component sheet | Complete |
| Provider selector | OpenAI, Anthropic | Default, Selected, Focus, Disabled | UI-001 + state atlas | Complete |
| API key field | Masked, Revealed | Default, Focus, Testing, Success, Error | UI-001 + state atlas | Complete |
| Emotion insight | Summary, Expanded details | Default, Low confidence, Strong negative | UI-002 + state atlas | Complete |
| Product emotion tag | Primary, Secondary | Default, Focus | UI-002 + component sheet | Complete |
| Capacity choice | 0, 1, 2, 3, Skip | Default, Selected, Focus, Disabled | UI-002 | Complete |
| Progress trail | Expression, Understanding, Matching, Conversation | Current, Complete, Blocked | UI-002, UI-003, UI-004 | Complete |
| Resonance status | 1v1, Room | Searching, Empty, Success, Stopped | UI-004 + state atlas | Complete |
| Voice-seed identity | Human, AI simulated | Default, Joining, Leaving | UI-005, UI-006, UI-007 + component sheet | Complete |
| Message | Own, Other, AI simulated, System | Sending, Sent, Failed | UI-006, UI-007 + component sheet/state atlas | Complete |
| Room task header | Listening, Naming, Cooling | Waiting, Active, Full, Invalid | UI-005 + state atlas | Complete |
| Inline status panel | Info, Success, Error, Safety | Default, Actionable | Component sheet + UI-008 | Complete |

## Page coverage

| Page ID | Requirement IDs | User task | Artifact reference | Status |
|---|---|---|---|---|
| UI-001 | FR-001, FR-003, FR-011, NFR-002, NFR-006 | Entry and API configuration: express current state, choose match type, provide a valid temporary key when needed | `design-assets/ui-001-api-config-desktop-v1.svg` + state atlas | Complete |
| UI-002 | FR-002, FR-010, AI-001 | Emotion understanding: understand the result and choose immediate matching or AI pre-chat | `design-assets/ui-002-emotion-understanding-desktop-v2.svg` + state atlas | Complete |
| UI-003 | AI-002, FR-009, FR-010 | AI pre-chat: add up to three low-pressure rounds without losing control | `design-assets/ui-003-prechat-desktop-v1.svg` + state atlas | Complete |
| UI-004 | FR-004, FR-007, FR-009 | Matching and waiting: understand honest search state and choose a fallback after 8 seconds | `design-assets/ui-004-no-match-desktop-v1.svg` + state atlas | Complete |
| UI-005 | FR-005, FR-007 | Room entry: understand room task, atmosphere, members, and history visibility | `design-assets/ui-005-room-entry-desktop-v1.svg` + state atlas | Complete |
| UI-006 | FR-006, FR-009, NFR-004 | Anonymous chat: exchange messages and understand identity/session state | `design-assets/ui-006-chat-desktop-v1.svg` + state atlas | Complete |
| UI-007 | FR-007, FR-008, AI-003 | AI companion: receive clearly disclosed transitional AI companionship | `design-assets/ui-007-ai-companion-desktop-v1.svg` + state atlas | Complete |
| UI-008 | FR-008, AI-003 | Safety restriction: understand why human matching is unavailable and choose a real-world next step | `design-assets/ui-008-safety-desktop-v1.svg` + state atlas | Complete |

## State coverage

| Page ID | Required states | Completed states | Artifact reference | Status |
|---|---|---|---|---|
| UI-001 | Empty, Input valid/invalid, Key unconfigured, Testing, Success, Error, Submitting | All listed states | UI-001 + PC state atlas | Complete |
| UI-002 | Loading, Default, Expanded, Low confidence, Strong negative, Capacity optional/hidden, AI error | All listed states | UI-002 + component sheet + PC state atlas | Complete |
| UI-003 | Round 1–3, Early finish, Forced convergence, Strong-negative stop, AI error | All listed states | UI-003 + PC state atlas | Complete |
| UI-004 | Searching, 8-second empty, Continue waiting, Switch type, Success, Exit | All listed states | UI-004 + PC state atlas | Complete |
| UI-005 | One-person waiting, Ready, Active, Full, Invalid room | All listed states | UI-005 + PC state atlas | Complete |
| UI-006 | Sending, Sent, Failed, Member join/leave, AI simulated, Peer left, Room ended | All listed states | UI-006 + component sheet + PC state atlas | Complete |
| UI-007 | Default, Generating, AI error, Entered from no-match, Entered from safety | All listed states | UI-007 + PC state atlas | Complete |
| UI-008 | Static safety guidance, AI available/unavailable, Exit | All listed states | UI-008 + PC state atlas | Complete |

## Responsive coverage

| Page ID | Target sizes | Verified sizes | Notes | Status |
|---|---|---|---|---|
| UI-001–UI-008 | 1440 PC | 1440 PC | Tablet/mobile are out of scope by explicit user decision; prior exploratory variants are not acceptance artifacts | Complete |

## Visual QA

- [x] Every PC screen and the state atlas have been rendered and visually inspected
- [x] Color, typography, spacing, shape, and icon language are consistent
- [x] No clipping, overflow, or unreadable content at the 1440px PC target
- [x] Contrast, focus visibility, keyboard flow, and PC interaction targets are specified
- [x] Reduced-motion and higher-opacity reading fallbacks are represented
- [x] No unexplained AI-template patterns, fake progress, fake people, or fake metrics

## Gaps and blockers

- No blocking product or design gap.
- PC-only scope is explicit; tablet/mobile exploratory variants are excluded from acceptance.
- Final artifact status remains Working until the user approves the final review checkpoint.
