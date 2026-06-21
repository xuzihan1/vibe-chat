import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { VibeChatFlow } from "./vibechat-flow";

const baseProfile = {
  primary_emotion: "中性",
  secondary_emotions: [],
  product_tags: ["想被听见"],
  valence: 0,
  intensity: 2,
  arousal: 2,
  keywords: ["此刻"],
  explanation: "听起来你想先找一个人说一说。",
  suitable_conversation: "从轻松、可随时退出的交流开始。",
  processing_stage: "觉察",
  conversation_need: "被倾听",
  capacity: 2,
  risk_level: 0,
  suitable_for_human_match: true,
  confidence: 0.8,
};

function jsonResponse(body: unknown, ok = true) {
  return { ok, json: async () => body };
}

async function connect(user: ReturnType<typeof userEvent.setup>) {
  await user.type(screen.getByLabelText("API Key"), "test-key");
  await user.click(screen.getByRole("button", { name: "测试连接" }));
  expect(await screen.findByText("此刻，你想从哪里说起？")).toBeInTheDocument();
}

describe("VibeChatFlow", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    vi.stubGlobal("crypto", { randomUUID: () => "operation-1" });
  });

  it("blocks 501 characters before analysis and reports the overage", async () => {
    const fetchMock = vi.fn().mockResolvedValue(jsonResponse({ status: "connected" }));
    vi.stubGlobal("fetch", fetchMock);
    const user = userEvent.setup();
    render(<VibeChatFlow />);
    await connect(user);

    fireEvent.change(screen.getByLabelText("写下此刻的心情或状态"), {
      target: { value: "情".repeat(501) },
    });
    await user.click(screen.getByRole("button", { name: "匹配单人" }));

    expect(screen.getByText("已超出 1 个字符")).toBeInTheDocument();
    expect(screen.getByRole("status")).toHaveTextContent("不能超过 500 个字符");
    expect(fetchMock).toHaveBeenCalledTimes(1);
  });

  it("shows a constrained insight and clears it on re-expression", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(jsonResponse({ status: "connected" }))
      .mockResolvedValueOnce(
        jsonResponse({
          profile: baseProfile,
          match_mode: "one_to_one",
          low_confidence: false,
          capacity_prompt_allowed: true,
          human_match_allowed: true,
          route: "standard",
        }),
      );
    vi.stubGlobal("fetch", fetchMock);
    const user = userEvent.setup();
    render(<VibeChatFlow />);
    await connect(user);

    await user.type(screen.getByLabelText("写下此刻的心情或状态"), "今天有点乱，想找个人听我说说。");
    await user.click(screen.getByRole("button", { name: "匹配单人" }));

    expect(await screen.findByText("我听见了一些此刻的线索")).toBeInTheDocument();
    expect(screen.getByText("想被听见")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "重新表达" }));
    expect(await screen.findByText("此刻，你想从哪里说起？")).toBeInTheDocument();
    expect(screen.getByLabelText("写下此刻的心情或状态")).toHaveValue("");
    expect(sessionStorage.getItem("vibechat.emotion-profile")).toBeNull();
  });

  it("routes crisis output to the safety view without human matching", async () => {
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(jsonResponse({ status: "connected" }))
      .mockResolvedValueOnce(
        jsonResponse({
          profile: {
            ...baseProfile,
            product_tags: ["需要现实帮助"],
            explanation: "听起来你正处于需要立即获得现实支持的时刻。",
            risk_level: 2,
            capacity: 0,
            suitable_for_human_match: false,
          },
          match_mode: "room",
          low_confidence: false,
          capacity_prompt_allowed: false,
          human_match_allowed: false,
          route: "safety",
        }),
      )
      .mockResolvedValueOnce(jsonResponse({
        reply: "我会以 AI 身份陪你。", profile: { ...baseProfile, risk_level: 2, capacity: 0, suitable_for_human_match: false },
        route: "safety", round: 0, complete: false, identity_type: "ai_companion",
      }));
    vi.stubGlobal("fetch", fetchMock);
    const user = userEvent.setup();
    render(<VibeChatFlow />);
    await connect(user);

    await user.type(screen.getByLabelText("写下此刻的心情或状态"), "我现在需要立即帮助。");
    await user.click(screen.getByRole("button", { name: "匹配聊天室" }));

    expect(await screen.findByText("你不必一个人扛住这一刻")).toBeInTheDocument();
    expect(screen.queryByText("立即匹配（准备中）")).not.toBeInTheDocument();
    expect(screen.getByText("联系当地紧急服务")).toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "进入 AI 陪伴" }));
    await user.click(screen.getByRole("button", { name: "开始" }));
    expect(await screen.findByLabelText("你的回应")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "发送回应" })).toBeEnabled();
  });

  it("restores the current-tab emotion result after the key is revalidated", async () => {
    sessionStorage.setItem("vibechat.emotion-text", "保留在标签页的表达");
    sessionStorage.setItem("vibechat.match-mode", "room");
    sessionStorage.setItem(
      "vibechat.emotion-profile",
      JSON.stringify({
        profile: baseProfile,
        match_mode: "room",
        low_confidence: false,
        capacity_prompt_allowed: true,
        human_match_allowed: true,
        route: "standard",
      }),
    );
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(jsonResponse({ status: "connected" })));
    const user = userEvent.setup();
    render(<VibeChatFlow />);

    await user.type(screen.getByLabelText("API Key"), "test-key");
    await user.click(screen.getByRole("button", { name: "测试连接" }));

    expect(await screen.findByText("情绪理解 · 聊天室方向")).toBeInTheDocument();
    expect(screen.getByText("听起来你想先找一个人说一说。")).toBeInTheDocument();
  });

  it("starts real matching and exposes honest fallback choices without fake progress", async () => {
    sessionStorage.setItem("vibechat.participant-id", "copied-tab-id");
    const fetchMock = vi
      .fn()
      .mockResolvedValueOnce(jsonResponse({ status: "connected" }))
      .mockResolvedValueOnce(jsonResponse({
        profile: { ...baseProfile, suitable_for_human_match: false }, match_mode: "one_to_one", low_confidence: false,
        capacity_prompt_allowed: true, human_match_allowed: false, route: "standard",
      }))
      .mockResolvedValueOnce(jsonResponse({
        status: "no_match", match_mode: "one_to_one",
        fallback_options: ["continue_waiting", "switch_mode", "ai_companion", "exit"],
      }))
      .mockResolvedValue(jsonResponse({
        status: "no_match", match_mode: "one_to_one",
        fallback_options: ["continue_waiting", "switch_mode", "ai_companion", "exit"],
      }));
    vi.stubGlobal("fetch", fetchMock);
    const user = userEvent.setup();
    render(<VibeChatFlow />);
    await connect(user);
    await user.type(screen.getByLabelText("写下此刻的心情或状态"), "想找人聊聊");
    await user.click(screen.getByRole("button", { name: "匹配单人" }));
    await user.click(await screen.findByRole("button", { name: "立即匹配" }));
    const matchRequest = JSON.parse(String(fetchMock.mock.calls[2][1]?.body));
    expect(matchRequest.participant_id).not.toBe("copied-tab-id");
    expect(matchRequest.profile.suitable_for_human_match).toBe(true);
    expect(await screen.findByText("暂时还没有合适的人")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "继续等待" })).toBeEnabled();
    expect(screen.getByRole("button", { name: "主动切换匹配形态" })).toBeEnabled();
    expect(screen.getByRole("button", { name: "进入 AI 陪伴" })).toBeEnabled();
    expect(screen.getByRole("button", { name: "启用演示模拟匹配" })).toBeDisabled();
    await user.click(screen.getByRole("checkbox", { name: /我确认启用明确标注的 AI 模拟用户/ }));
    expect(screen.getByRole("button", { name: "启用演示模拟匹配" })).toBeEnabled();
    expect(screen.queryByText(/\d+%/)).not.toBeInTheDocument();
    await user.click(screen.getByRole("button", { name: "继续等待" }));
    expect(screen.getByText("仍在继续等待")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: "正在继续等待" })).toBeDisabled();
    expect(screen.getByRole("button", { name: "主动切换匹配形态" })).toBeEnabled();
    await waitFor(() => expect(fetchMock.mock.calls.length).toBeGreaterThanOrEqual(4), { timeout: 1500 });
    expect(screen.getByText("仍在继续等待")).toBeInTheDocument();
  });
});
