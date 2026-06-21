# VibeChat 本地验收矩阵

Status: local release candidate; public deployment, live Provider calls, 1440px visual approval and independent review remain external gates.

| Requirement | Local evidence | Status |
|---|---|---|
| FR-001–FR-002 / AI-001 | `test_emotion_analysis.py`, UI expression/insight/safety flows | local pass |
| FR-003–FR-004 | `test_matching.py`, `test_match_api.py`; fixed filters, six scores, threshold and atomic admission | local pass |
| FR-005–FR-006 | `test_chat_flow.py`; WSS identity, ordered send/receive, dedup, leave and deletion | local pass |
| FR-007 | exact 8-second server timing and four explicit fallback choices | local pass |
| FR-008 | crisis blocks human pool; safety page retains real-world actions | local pass |
| FR-009–FR-010 | temporary lifecycle, re-expression, exit and current-tab state | local pass |
| FR-011 | Provider selection, masked Key and connection boundary | local pass; live Keys pending |
| AI-002 | maximum 3 rounds, explicit calls, full profile/safety re-evaluation | local contract pass; live call pending |
| AI-003 | disclosed companion and confirmed `ai_simulated` branch | local contract pass; live call pending |
| NFR-001–NFR-006 | single-instance runtime, input bounds, safe logging, reduced motion and responsive CSS | local pass; public/1440px pending |

## Privacy audit targets

- No API Key in URL, Cookie, WebSocket, SQLite, logs or response bodies.
- Request logs contain method/path/status/correlation ID only; they exclude emotional text, prechat text and chat bodies.
- Product tags never participate in deterministic matching.
- Match reasons exclude other participants' source text, score, experience and identity.
- AI calls occur only after explicit connection analysis, prechat, companion or confirmed demo actions.

## External blockers

- Valid temporary OpenAI and Anthropic Keys plus authorization for real calls.
- Authorized public single-instance deployment with HTTPS/WSS and writable SQLite volume.
- Required 1440px design/accessibility screenshots and final design approval.
- Clean-context independent review and completion gate PASS.

