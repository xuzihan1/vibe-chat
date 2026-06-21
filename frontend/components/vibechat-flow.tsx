"use client";

import { useEffect, useRef, useState } from "react";

import { ProviderConfig } from "./provider-config";

type Provider = "openai" | "anthropic";
type MatchMode = "one_to_one" | "room";
type ProviderCredential = { provider: Provider; apiKey: string; baseUrl: string; model: string };

type EmotionProfile = {
  primary_emotion: string;
  secondary_emotions: string[];
  product_tags: string[];
  valence: number;
  intensity: number;
  arousal: number;
  keywords: string[];
  explanation: string;
  suitable_conversation: string;
  processing_stage: string;
  conversation_need: string;
  capacity: number;
  risk_level: 0 | 1 | 2;
  suitable_for_human_match: boolean;
  confidence: number;
};

type AnalysisResult = {
  profile: EmotionProfile;
  match_mode: MatchMode;
  low_confidence: boolean;
  capacity_prompt_allowed: boolean;
  human_match_allowed: boolean;
  route: "standard" | "low_pressure" | "safety";
};

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
const TEXT_KEY = "vibechat.emotion-text";
const MODE_KEY = "vibechat.match-mode";
const PROFILE_KEY = "vibechat.emotion-profile";

type MatchState = {
  status: "waiting" | "no_match" | "matched";
  match_mode: MatchMode;
  target_id?: string;
  reason?: string;
  fallback_options?: string[];
  demo_mode?: boolean;
};

type AIResult = { reply: string; profile: EmotionProfile; route: AnalysisResult["route"]; round: number; complete: boolean; identity_type: "ai_prechat" | "ai_companion" | "ai_simulated" };

export function VibeChatFlow() {
  const [credential, setCredential] = useState<ProviderCredential | null>(null);
  const [text, setText] = useState("");
  const [mode, setMode] = useState<MatchMode | null>(null);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [status, setStatus] = useState("");
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [isMatching, setIsMatching] = useState(false);
  const [match, setMatch] = useState<MatchState | null>(null);
  const [aiBranch, setAiBranch] = useState<"prechat" | "companion" | null>(null);
  const [participantIdValue] = useState(() => crypto.randomUUID());

  function handleValidated(provider: Provider, apiKey: string, baseUrl: string, model: string) {
    setCredential({ provider, apiKey, baseUrl, model });
    const savedText = sessionStorage.getItem(TEXT_KEY);
    const savedMode = sessionStorage.getItem(MODE_KEY);
    const savedProfile = sessionStorage.getItem(PROFILE_KEY);
    if (savedText) setText(savedText);
    if (savedMode === "one_to_one" || savedMode === "room") setMode(savedMode);
    if (savedProfile) {
      try {
        const parsed: unknown = JSON.parse(savedProfile);
        if (isAnalysisResult(parsed)) {
          setResult(parsed);
          setStatus("");
          return;
        }
      } catch {
        sessionStorage.removeItem(PROFILE_KEY);
      }
    }
    setStatus("连接已验证。现在可以表达此刻的状态。");
  }

  function updateText(nextText: string) {
    setText(nextText);
    if (nextText) sessionStorage.setItem(TEXT_KEY, nextText);
    else sessionStorage.removeItem(TEXT_KEY);
    setStatus("");
  }

  async function analyze(matchMode: MatchMode) {
    if (!credential || isAnalyzing) return;
    const normalized = text.trim();
    if (!normalized || normalized.length > 500) {
      setStatus(normalized ? "表达内容不能超过 500 个字符。" : "请先写下一点此刻的感受。");
      return;
    }

    setMode(matchMode);
    sessionStorage.setItem(MODE_KEY, matchMode);
    setIsAnalyzing(true);
    setStatus("正在理解这段表达，不会在此时进入真人匹配…");
    try {
      const response = await fetch(`${API_BASE_URL}/v1/emotions/analyze`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          provider: credential.provider,
          api_key: credential.apiKey,
          base_url: credential.baseUrl,
          model: credential.model,
          operation_id: crypto.randomUUID(),
          text: normalized,
          match_mode: matchMode,
        }),
      });
      const payload = (await response.json()) as AnalysisResult & { message?: string };
      if (!response.ok) throw new Error(payload.message ?? "这次理解没有完成，请重试。");
      setResult(payload);
      sessionStorage.setItem(PROFILE_KEY, JSON.stringify(payload));
      setStatus("");
    } catch (error) {
      setResult(null);
      setStatus(
        error instanceof Error && error.message !== "Failed to fetch"
          ? error.message
          : "无法连接到理解服务，请检查本地后端后重试。",
      );
    } finally {
      setIsAnalyzing(false);
    }
  }

  function reExpress() {
    setText("");
    setMode(null);
    setResult(null);
    setStatus("");
    setMatch(null);
    setAiBranch(null);
    sessionStorage.removeItem(TEXT_KEY);
    sessionStorage.removeItem(MODE_KEY);
    sessionStorage.removeItem(PROFILE_KEY);
  }

  function participantId() {
    // sessionStorage is copied when a browser tab is duplicated, which made two
    // real people look like one participant. Keep identity scoped to this page instance.
    return participantIdValue;
  }

  async function startMatch(nextMode = mode) {
    if (!result || !nextMode || isMatching) return;
    const humanMatchAllowed = result.route !== "safety" && result.profile.risk_level !== 2;
    if (!humanMatchAllowed) {
      setStatus("当前理解结果未通过真人匹配安全检查，请重新表达后再试。");
      return;
    }
    const matchProfile = { ...result.profile, suitable_for_human_match: true };
    setIsMatching(true);
    setStatus("正在寻找真实在线候选…");
    try {
      const response = await fetch(`${API_BASE_URL}/v1/matches/join`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({ participant_id: participantId(), match_mode: nextMode, profile: matchProfile }),
      });
      const payload = await response.json().catch(() => ({})) as Partial<MatchState> & { message?: string };
      if (!response.ok || !payload.status || !payload.match_mode) {
        setStatus(payload.message ?? "暂时无法开始匹配，请重试。");
        return;
      }
      setMode(nextMode);
      setMatch(payload as MatchState);
      setStatus("");
    } catch {
      setStatus("无法连接到匹配服务，请确认本地后端仍在运行后重试。");
    } finally {
      setIsMatching(false);
    }
  }

  async function leaveMatch(restartMode?: MatchMode) {
    await fetch(`${API_BASE_URL}/v1/matches/${participantId()}`, { method: "DELETE" });
    setMatch(null);
    if (restartMode) await startMatch(restartMode);
    else reExpress();
  }

  async function startDemoMatch() {
    if (!result || !mode) return;
    const response = await fetch(`${API_BASE_URL}/v1/demo/matches`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ participant_id: participantId(), match_mode: mode, profile: result.profile }),
    });
    const payload = (await response.json()) as MatchState & { message?: string };
    if (!response.ok) { setStatus(payload.message ?? "无法启用演示模式。"); return; }
    setMatch(payload);
  }

  function chooseCapacity(capacity: number) {
    if (!result || !result.capacity_prompt_allowed) return;
    const updated = {
      ...result,
      profile: { ...result.profile, capacity },
    };
    setResult(updated);
    sessionStorage.setItem(PROFILE_KEY, JSON.stringify(updated));
  }

  if (!credential) return <ProviderConfig onValidated={handleValidated} />;

  if (result?.route === "safety") {
    if (aiBranch === "companion" && credential) return <AIView kind="companion" credential={credential} result={result} onResult={(next) => setResult({ ...result, profile: next.profile, route: next.route })} onClose={() => setAiBranch(null)} />;
    return <SafetyView result={result} onCompanion={() => setAiBranch("companion")} onReExpress={reExpress} />;
  }

  if (result && aiBranch && credential) {
    return <AIView kind={aiBranch} credential={credential} result={result} onResult={(next) => setResult({ ...result, profile: next.profile, route: next.route, human_match_allowed: next.route !== "safety", capacity_prompt_allowed: next.route === "standard" })} onClose={() => setAiBranch(null)} />;
  }

  if (result && match) {
    return <MatchingView state={match} participantId={participantId()} profile={result.profile} credential={credential!} onState={setMatch} onSwitch={() => leaveMatch(mode === "room" ? "one_to_one" : "room")} onCompanion={() => setAiBranch("companion")} onDemo={startDemoMatch} onExit={() => leaveMatch()} />;
  }

  if (result) {
    return (
      <InsightView
        result={result}
        mode={mode}
        onCapacity={chooseCapacity}
        onMatch={() => startMatch()}
        isMatching={isMatching}
        status={status}
        onPrechat={() => setAiBranch("prechat")}
        onReExpress={reExpress}
      />
    );
  }

  const remaining = 500 - text.length;
  return (
    <section className="expression-panel" aria-labelledby="expression-title">
      <p className="step-label">连接已验证 · 只在当前标签页保留</p>
      <h2 id="expression-title">此刻，你想从哪里说起？</h2>
      <p className="section-copy">不用整理得很完整。系统会先展示理解结果，由你决定下一步。</p>
      <label htmlFor="emotion-text">写下此刻的心情或状态</label>
      <textarea
        id="emotion-text"
        value={text}
        onChange={(event) => updateText(event.target.value)}
        rows={6}
        disabled={isAnalyzing}
        aria-describedby="character-count analysis-status"
        placeholder="例如：今天发生了很多事，我有点乱，只想先找个人听我说说……"
      />
      <p id="character-count" className={remaining < 0 ? "character-count character-count-error" : "character-count"}>
        {remaining >= 0 ? `还可以输入 ${remaining} 个字符` : `已超出 ${Math.abs(remaining)} 个字符`}
      </p>
      <div className="mode-actions" aria-label="选择匹配形态">
        <button type="button" className="secondary-button" disabled={isAnalyzing} onClick={() => analyze("room")}>
          匹配聊天室
        </button>
        <button type="button" className="primary-button" disabled={isAnalyzing} onClick={() => analyze("one_to_one")}>
          匹配单人
        </button>
      </div>
      <div id="analysis-status" className="status" role="status" aria-live="polite">
        <span className="status-mark" aria-hidden="true" />
        <span>{status || "选择形态后，系统会先展示情绪理解，不会直接把你送入聊天。"}</span>
      </div>
    </section>
  );
}

function isAnalysisResult(value: unknown): value is AnalysisResult {
  if (!value || typeof value !== "object") return false;
  const candidate = value as Partial<AnalysisResult>;
  return (
    (candidate.match_mode === "one_to_one" || candidate.match_mode === "room") &&
    (candidate.route === "standard" || candidate.route === "low_pressure" || candidate.route === "safety") &&
    typeof candidate.human_match_allowed === "boolean" &&
    typeof candidate.capacity_prompt_allowed === "boolean" &&
    !!candidate.profile &&
    typeof candidate.profile.explanation === "string" &&
    typeof candidate.profile.risk_level === "number"
  );
}

function InsightView({
  result,
  mode,
  onCapacity,
  onReExpress,
  onMatch,
  onPrechat,
  isMatching,
  status,
}: {
  result: AnalysisResult;
  mode: MatchMode | null;
  onCapacity: (capacity: number) => void;
  onReExpress: () => void;
  onMatch: () => void;
  onPrechat: () => void;
  isMatching: boolean;
  status: string;
}) {
  const profile = result.profile;
  return (
    <section className="insight-panel" aria-labelledby="insight-title">
      <p className="step-label">情绪理解 · {mode === "room" ? "聊天室" : "单人"}方向</p>
      <h2 id="insight-title">{result.low_confidence ? "我可能没有完全理解" : "我听见了一些此刻的线索"}</h2>
      <div className="tag-row" aria-label="情绪标签">
        {profile.product_tags.map((tag) => <span className="emotion-tag" key={tag}>{tag}</span>)}
      </div>
      <p className="insight-summary">{profile.explanation}</p>
      <dl className="insight-details">
        <div><dt>情绪强度</dt><dd>{profile.intensity} / 5</dd></div>
        <div><dt>更适合的交流</dt><dd>{profile.suitable_conversation}</dd></div>
        <div><dt>此刻的需要</dt><dd>{profile.conversation_need}</dd></div>
        <div><dt>当前阶段</dt><dd>{profile.processing_stage}</dd></div>
      </dl>
      {result.route === "low_pressure" && (
        <div className="care-note" role="note">
          现在不再追问你能承载多少。系统只会保留低压力路径，也不会要求你照顾别人。
        </div>
      )}
      {result.capacity_prompt_allowed && (
        <fieldset className="capacity-fieldset">
          <legend>如果愿意，你现在还有多少余力听别人说？</legend>
          <p>这是可选项，跳过不会被视为高承载。</p>
          <div className="capacity-options">
            {[
              [0, "完全没有"],
              [1, "一点点"],
              [2, "可以互相聊"],
              [3, "也愿意倾听"],
            ].map(([value, label]) => (
              <button
                type="button"
                className={profile.capacity === value ? "capacity-option capacity-option-selected" : "capacity-option"}
                key={value}
                onClick={() => onCapacity(Number(value))}
              >
                {label}
              </button>
            ))}
          </div>
        </fieldset>
      )}
      <div className="next-actions">
        <button type="button" className="primary-button" disabled={isMatching} onClick={onMatch}>
          {isMatching ? "正在匹配…" : "立即匹配"}
        </button>
        <button type="button" className="secondary-button" onClick={onPrechat}>
          让 AI 再了解我
        </button>
        <button type="button" className="quiet-action" onClick={onReExpress}>重新表达</button>
      </div>
      {status && <div className="status" role="status" aria-live="polite"><span className="status-mark" aria-hidden="true" /><span>{status}</span></div>}
    </section>
  );
}

function MatchingView({ state, participantId, profile, credential, onState, onSwitch, onCompanion, onDemo, onExit }: {
  state: MatchState;
  participantId: string;
  profile: EmotionProfile;
  credential: ProviderCredential;
  onState: (state: MatchState) => void;
  onSwitch: () => void;
  onCompanion: () => void;
  onDemo: () => void;
  onExit: () => void;
}) {
  const [demoConsent, setDemoConsent] = useState(false);
  const [continuing, setContinuing] = useState(false);
  useEffect(() => {
    if (state.status === "matched") return;
    const timer = window.setInterval(async () => {
      const response = await fetch(`${API_BASE_URL}/v1/matches/${participantId}`);
      if (response.ok) onState((await response.json()) as MatchState);
    }, 500);
    return () => window.clearInterval(timer);
  }, [participantId, state.status, onState]);

  if (state.status === "matched") {
    return <ChatView sessionId={state.target_id!} participantId={participantId} mode={state.match_mode} profile={profile} credential={credential} reason={state.reason} demoMode={state.demo_mode === true} onExit={onExit} />;
  }

  return (
    <section className="matching-panel" aria-labelledby="match-title">
      <p className="step-label">真实候选搜索 · {state.match_mode === "room" ? "聊天室" : "单人"}</p>
      <h2 id="match-title">{state.status === "no_match" ? (continuing ? "仍在继续等待" : "暂时还没有合适的人") : "正在寻找合适的连接"}</h2>
      <p>{state.status === "no_match" ? (continuing ? "搜索仍在后台继续。你也可以随时切换匹配形态、进入 AI 陪伴或退出。" : "我们不会降低标准凑合匹配。你可以继续等，也可以主动选择其他路径。") : "这里只显示真实状态，不会用假进度、假人数或模拟候选填满等待。"}</p>
      {state.status === "waiting" && <div className="waiting-pulse" role="status" aria-live="polite">搜索仍在进行中…</div>}
      {state.status === "no_match" && (
        <div className="fallback-actions">
          {continuing && <div className="waiting-pulse" role="status" aria-live="polite">仍在候选池中持续搜索…</div>}
          <button type="button" className="primary-button" disabled={continuing} onClick={() => setContinuing(true)}>{continuing ? "正在继续等待" : "继续等待"}</button>
          <button type="button" className="secondary-button" onClick={onSwitch}>主动切换匹配形态</button>
          <button type="button" className="secondary-button" onClick={onCompanion}>进入 AI 陪伴</button>
          <div className="demo-box">
            <label><input type="checkbox" checked={demoConsent} onChange={(event) => setDemoConsent(event.target.checked)} /> 我确认启用明确标注的 AI 模拟用户，并允许后续消息产生额外模型调用</label>
            <button type="button" className="secondary-button" disabled={!demoConsent} onClick={onDemo}>启用演示模拟匹配</button>
          </div>
          <button type="button" className="quiet-action" onClick={onExit}>退出</button>
        </div>
      )}
      {state.status === "waiting" && <button type="button" className="quiet-action" onClick={onExit}>停止并退出</button>}
    </section>
  );
}

type ChatMessage = { sequence?: number; participant_id: string; nickname: string; body: string; identity_type?: string };
type ChatMember = { participant_id: string; nickname: string; voice_seed: string; identity_type: "human" | "ai_simulated" };

function ChatView({ sessionId, participantId, mode, profile, credential, reason, demoMode, onExit }: { sessionId: string; participantId: string; mode: MatchMode; profile: EmotionProfile; credential: ProviderCredential; reason?: string; demoMode: boolean; onExit: () => void }) {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [identity, setIdentity] = useState<{ nickname: string; voice_seed: string } | null>(null);
  const [members, setMembers] = useState<ChatMember[]>([]);
  const socketRef = useRef<WebSocket | null>(null);
  const [draft, setDraft] = useState("");
  const [status, setStatus] = useState("正在进入临时聊天…");
  const [demoBusy, setDemoBusy] = useState(false);

  useEffect(() => {
    const wsBase = API_BASE_URL.replace(/^http/, "ws");
    const ws = new WebSocket(`${wsBase}/ws/chat?session_id=${encodeURIComponent(sessionId)}&participant_id=${encodeURIComponent(participantId)}`);
    ws.onmessage = (event) => {
      const data = JSON.parse(event.data) as { type: string; identity?: { nickname: string; voice_seed: string }; history?: ChatMessage[]; members?: ChatMember[]; body?: string; participant_id?: string; nickname?: string; sequence?: number; code?: string; ended?: boolean };
      if (data.type === "chat_ready") { setIdentity(data.identity ?? null); setMessages(data.history ?? []); setMembers(data.members ?? []); setStatus("已连接。消息只保留在本轮会话中。"); }
      if (data.type === "chat_message") setMessages((current) => [...current, data as ChatMessage]);
      if (data.type === "member_left") setStatus(data.ended ? "对方已离开，本轮不能继续发送。" : "一位成员已离开。");
      if (data.type === "error") setStatus(data.code === "CHAT_ENDED" ? "本轮聊天已经结束。" : "消息发送失败，请检查后重试。");
    };
    ws.onclose = () => setStatus("连接已关闭，本轮不会恢复。");
    socketRef.current = ws;
    return () => { socketRef.current = null; ws.close(); };
  }, [participantId, sessionId]);

  function send() {
    const text = draft.trim();
    const socket = socketRef.current;
    if (!socket || socket.readyState !== WebSocket.OPEN || !text || text.length > 500) { setStatus("消息需为 1–500 个字符，并且聊天仍处于连接状态。"); return; }
    socket.send(JSON.stringify({ type: "send_message", command_id: crypto.randomUUID(), payload: { text } }));
    setDraft("");
    setStatus("正在发送…");
    if (demoMode && !demoBusy) void addDemoReply(text);
  }

  async function addDemoReply(userMessage: string) {
    setDemoBusy(true);
    const response = await fetch(`${API_BASE_URL}/v1/ai/demo`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ provider: credential.provider, api_key: credential.apiKey, base_url: credential.baseUrl, model: credential.model, profile, match_mode: mode, message: userMessage, source: "demo" }) });
    const payload = (await response.json()) as AIResult & { message?: string };
    if (!response.ok) { setStatus(payload.message ?? "AI 模拟用户生成失败。"); setDemoBusy(false); return; }
    const simulated = members.find((member) => member.identity_type === "ai_simulated");
    setMessages((current) => [...current, { participant_id: simulated?.participant_id ?? "ai-simulated", nickname: simulated?.nickname ?? "AI 模拟用户", body: payload.reply, identity_type: "ai_simulated" }]);
    setStatus("AI 模拟用户已明确标注；每次用户发送最多生成一条回复。");
    setDemoBusy(false);
  }

  return <section className="chat-panel" aria-labelledby="chat-title">
    <p className="step-label">{mode === "room" ? "任务型聊天室" : "匿名单人聊天"} · 临时会话</p>
    <h2 id="chat-title">{identity ? `你是「${identity.nickname}」` : "正在生成临时身份"}</h2>
    <p>{reason ?? "匹配仅基于允许公开的交流维度。"}</p>
    {demoMode && <div className="care-note" role="note">演示模式：当前会话中的模拟参与者和消息均明确标注，不代表真人在线。</div>}
    {demoMode && <div className="tag-row" aria-label="演示参与者">{members.filter((member) => member.identity_type === "ai_simulated").map((member) => <span className="emotion-tag" key={member.participant_id}>{member.nickname}</span>)}</div>}
    {mode === "room" && <div className="care-note">后加入成员可以看到本轮此前消息；最后一人离开后全部删除。</div>}
    <div className="message-list" aria-live="polite">{messages.length ? messages.map((message, index) => <div className={message.identity_type === "ai_simulated" ? "message ai-message" : "message"} key={`${message.sequence ?? "ai"}-${index}`}><strong>{message.identity_type === "ai_simulated" ? "AI 模拟用户" : message.nickname}</strong><span>{message.body}</span></div>) : <p>还没有消息。可以从一句简单的问候开始。</p>}</div>
    <label htmlFor="chat-message">发送消息</label><textarea id="chat-message" rows={3} value={draft} onChange={(event) => setDraft(event.target.value)} maxLength={501} /><p className="character-count">还可以输入 {500 - draft.length} 个字符</p>
    <div className="next-actions"><button className="primary-button" type="button" onClick={send}>发送</button><button className="quiet-action" type="button" onClick={onExit}>退出并清理</button></div>
    {demoMode && <div className="privacy-note">你每发送一条消息，最多触发一个 AI 模拟用户回复。{demoBusy ? "正在生成回复…" : ""}</div>}
    <div className="status" role="status">{status}</div>
  </section>;
}

function AIView({ kind, credential, result, onResult, onClose }: { kind: "prechat" | "companion"; credential: ProviderCredential; result: AnalysisResult; onResult: (result: AIResult) => void; onClose: () => void }) {
  const [round, setRound] = useState(0);
  const [draft, setDraft] = useState("");
  const [replies, setReplies] = useState<string[]>([]);
  const [complete, setComplete] = useState(false);
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState(kind === "prechat" ? "每次只会提出一个低压力问题，最多三轮。" : "这是 AI，不是真人或专业救援服务。");
  const hasStarted = kind === "companion" ? replies.length > 0 : round > 0;

  async function talk() {
    if (busy || (hasStarted && !draft.trim())) return;
    setBusy(true);
    setStatus("AI 正在回应…");
    const endpoint = kind === "prechat" ? "prechat" : "companion";
    const response = await fetch(`${API_BASE_URL}/v1/ai/${endpoint}`, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ provider: credential.provider, api_key: credential.apiKey, base_url: credential.baseUrl, model: credential.model, profile: result.profile, match_mode: result.match_mode, message: draft.trim(), round, source: kind }) });
    const payload = (await response.json()) as AIResult & { message?: string };
    if (!response.ok) { setStatus(payload.message ?? "AI 暂时不可用，当前操作已停止。"); setBusy(false); return; }
    setReplies((current) => [...current, payload.reply]);
    setRound(payload.round);
    setComplete(payload.complete);
    setDraft("");
    setStatus(payload.complete ? "预聊已收敛，更新后的画像会再次经过安全闸门。" : "你可以回应，也可以随时结束。");
    onResult(payload);
    setBusy(false);
  }

  return <section className="ai-panel" aria-labelledby="ai-title">
    <p className="step-label">{kind === "prechat" ? `AI 轻量预聊 · ${round}/3` : "AI 陪伴 · 明确披露"}</p>
    <h2 id="ai-title">{kind === "prechat" ? "让 AI 再了解一点" : "此刻由 AI 陪你说一会儿"}</h2>
    <div className="care-note">AI 可能出错，不是医疗、危机干预或真人救援；你始终可以退出。</div>
    <div className="message-list" aria-live="polite">{replies.map((reply, index) => <div className="message ai-message" key={index}><strong>{kind === "prechat" ? "AI 预聊" : "AI 陪伴"}</strong><span>{reply}</span></div>)}</div>
    {!complete && <><label htmlFor="ai-reply">{hasStarted ? "你的回应" : kind === "prechat" ? "点击开始，由 AI 提出第一个问题" : "点击开始，让 AI 先回应此刻的状态"}</label>{hasStarted && <textarea id="ai-reply" rows={3} value={draft} maxLength={500} onChange={(event) => setDraft(event.target.value)} />}<button type="button" className="primary-button" disabled={busy} onClick={talk}>{hasStarted ? "发送回应" : "开始"}</button></>}
    <div className="next-actions"><button type="button" className="secondary-button" onClick={onClose}>{kind === "prechat" ? "结束预聊并返回" : "离开 AI 陪伴"}</button></div>
    <div className="status" role="status">{status}</div>
  </section>;
}

function SafetyView({ result, onCompanion, onReExpress }: { result: AnalysisResult; onCompanion: () => void; onReExpress: () => void }) {
  return (
    <section className="safety-panel" aria-labelledby="safety-title">
      <p className="step-label">先停一下真人匹配</p>
      <h2 id="safety-title">你不必一个人扛住这一刻</h2>
      <p>{result.profile.explanation}</p>
      <div className="safety-actions">
        <div><strong>联系一位可信任的人</strong><span>把此刻的情况直接告诉能陪在你身边的人。</span></div>
        <div><strong>联系当地紧急服务</strong><span>如果你或他人正处于立即危险中，请优先寻求当地紧急帮助。</span></div>
        <div><strong>先离开可能造成伤害的环境</strong><span>如果可以，移动到更安全、有人陪伴的地方。</span></div>
      </div>
      <p className="safety-boundary">VibeChat 不是医疗或紧急救援服务；系统不会替你拨号或发送消息。</p>
      <div className="next-actions">
        <button type="button" className="secondary-button" onClick={onCompanion}>
          进入 AI 陪伴
        </button>
        <button type="button" className="quiet-action" onClick={onReExpress}>重新表达</button>
      </div>
    </section>
  );
}
