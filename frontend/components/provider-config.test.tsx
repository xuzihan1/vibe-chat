import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { ProviderConfig } from "./provider-config";

describe("ProviderConfig", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
    vi.stubGlobal("crypto", { randomUUID: () => "operation-1" });
  });

  it("keeps provider and key in sessionStorage so refresh can restore them", async () => {
    sessionStorage.setItem("vibechat.provider", "anthropic");
    sessionStorage.setItem("vibechat.api-key", "session-only-key");
    sessionStorage.setItem("vibechat.provider-base-url", "https://gateway.example/v1");
    sessionStorage.setItem("vibechat.provider-model", "custom-model");
    render(<ProviderConfig />);

    expect(await screen.findByRole("radio", { name: "Anthropic" })).toBeChecked();
    expect(screen.getByLabelText("API Key")).toHaveValue("session-only-key");
    expect(screen.getByLabelText("Base URL")).toHaveValue("https://gateway.example/v1");
    expect(screen.getByLabelText("Model")).toHaveValue("custom-model");
  });

  it("shows an inline success without rendering the key", async () => {
    const fetchMock = vi.fn().mockResolvedValue({ ok: true, json: async () => ({ status: "connected" }) });
    vi.stubGlobal("fetch", fetchMock);
    const user = userEvent.setup();
    const { container } = render(<ProviderConfig />);

    await user.type(screen.getByLabelText("API Key"), "marked-secret");
    await user.click(screen.getByRole("button", { name: "测试连接" }));

    expect(await screen.findByText("OpenAI 连接已验证")).toBeInTheDocument();
    expect(container.textContent).not.toContain("marked-secret");
    expect(JSON.parse(fetchMock.mock.calls[0][1].body as string)).toMatchObject({
      base_url: "https://api.openai.com/v1",
      model: "gpt-5.5",
    });
  });

  it("keeps a safe provider failure next to the action", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({
      ok: false,
      json: async () => ({ message: "连接未通过，请检查所选服务与 API Key。" }),
    }));
    const user = userEvent.setup();
    render(<ProviderConfig />);

    await user.type(screen.getByLabelText("API Key"), "invalid-key");
    await user.click(screen.getByRole("button", { name: "测试连接" }));

    await waitFor(() => {
      expect(screen.getByRole("status")).toHaveTextContent("连接未通过");
    });
  });

  it("normalizes browser network failures into a recoverable message", async () => {
    vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
    const user = userEvent.setup();
    render(<ProviderConfig />);

    await user.type(screen.getByLabelText("API Key"), "invalid-key");
    await user.click(screen.getByRole("button", { name: "测试连接" }));

    expect(await screen.findByText("无法连接到服务，请检查本地服务后重试。")).toBeInTheDocument();
  });
});
