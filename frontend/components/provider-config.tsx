"use client";

import { FormEvent, useEffect, useId, useState } from "react";

type Provider = "openai" | "anthropic";
type ConnectionState = "unconfigured" | "testing" | "success" | "error";

const PROVIDER_KEY = "vibechat.provider";
const API_KEY = "vibechat.api-key";
const BASE_URL_KEY = "vibechat.provider-base-url";
const MODEL_KEY = "vibechat.provider-model";
const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
const DEFAULTS: Record<Provider, { baseUrl: string; model: string }> = {
  openai: { baseUrl: "https://api.openai.com/v1", model: "gpt-5.5" },
  anthropic: { baseUrl: "https://api.anthropic.com/v1", model: "claude-sonnet-4-6" },
};

type ProviderConfigProps = {
  onValidated?: (provider: Provider, apiKey: string, baseUrl: string, model: string) => void;
};

export function ProviderConfig({ onValidated }: ProviderConfigProps = {}) {
  const keyInputId = useId();
  const [provider, setProvider] = useState<Provider>("openai");
  const [apiKey, setApiKey] = useState("");
  const [baseUrl, setBaseUrl] = useState(DEFAULTS.openai.baseUrl);
  const [model, setModel] = useState(DEFAULTS.openai.model);
  const [showKey, setShowKey] = useState(false);
  const [connectionState, setConnectionState] =
    useState<ConnectionState>("unconfigured");
  const [message, setMessage] = useState("尚未测试连接");

  useEffect(() => {
    const savedProvider = sessionStorage.getItem(PROVIDER_KEY);
    const savedKey = sessionStorage.getItem(API_KEY);
    const savedBaseUrl = sessionStorage.getItem(BASE_URL_KEY);
    const savedModel = sessionStorage.getItem(MODEL_KEY);
    if (savedProvider === "openai" || savedProvider === "anthropic") {
      // Browser-only session state is restored after hydration by design.
      // eslint-disable-next-line react-hooks/set-state-in-effect
      setProvider(savedProvider);
    }
    if (savedKey) {
      setApiKey(savedKey);
    }
    if (savedBaseUrl) setBaseUrl(savedBaseUrl);
    else if (savedProvider === "anthropic") setBaseUrl(DEFAULTS.anthropic.baseUrl);
    if (savedModel) setModel(savedModel);
    else if (savedProvider === "anthropic") setModel(DEFAULTS.anthropic.model);
  }, []);

  function updateProvider(nextProvider: Provider) {
    setProvider(nextProvider);
    sessionStorage.setItem(PROVIDER_KEY, nextProvider);
    setBaseUrl(DEFAULTS[nextProvider].baseUrl);
    setModel(DEFAULTS[nextProvider].model);
    sessionStorage.setItem(BASE_URL_KEY, DEFAULTS[nextProvider].baseUrl);
    sessionStorage.setItem(MODEL_KEY, DEFAULTS[nextProvider].model);
    setConnectionState("unconfigured");
    setMessage("服务已切换，请重新测试连接");
  }

  function updateConnectionField(key: "baseUrl" | "model", value: string) {
    if (key === "baseUrl") {
      setBaseUrl(value);
      if (value) sessionStorage.setItem(BASE_URL_KEY, value); else sessionStorage.removeItem(BASE_URL_KEY);
    } else {
      setModel(value);
      if (value) sessionStorage.setItem(MODEL_KEY, value); else sessionStorage.removeItem(MODEL_KEY);
    }
    setConnectionState("unconfigured");
    setMessage("连接参数已修改，请重新测试连接");
  }

  function updateKey(nextKey: string) {
    setApiKey(nextKey);
    if (nextKey) sessionStorage.setItem(API_KEY, nextKey);
    else sessionStorage.removeItem(API_KEY);
    setConnectionState("unconfigured");
    setMessage(nextKey ? "Key 已保存在当前标签页，尚未测试" : "尚未测试连接");
  }

  async function testConnection(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!baseUrl.trim() || !apiKey.trim() || !model.trim()) {
      setConnectionState("error");
      setMessage("请完整填写 Base URL、API Key 和 Model。");
      return;
    }
    setConnectionState("testing");
    setMessage("正在验证连接，请稍候…");
    try {
      const response = await fetch(`${API_BASE_URL}/v1/providers/test`, {
        method: "POST",
        headers: { "content-type": "application/json" },
        body: JSON.stringify({
          provider,
          api_key: apiKey,
          base_url: baseUrl,
          model,
          operation_id: crypto.randomUUID(),
        }),
      });
      const result = (await response.json()) as { message?: string };
      if (!response.ok) throw new Error(result.message ?? "连接测试失败，请稍后重试。");
      setConnectionState("success");
      setMessage(`${provider === "openai" ? "OpenAI" : "Anthropic"} 连接已验证`);
      onValidated?.(provider, apiKey, baseUrl, model);
    } catch (error) {
      setConnectionState("error");
      const safeMessage =
        error instanceof Error && error.message !== "Failed to fetch"
          ? error.message
          : "无法连接到服务，请检查本地服务后重试。";
      setMessage(safeMessage);
    }
  }

  return (
    <form className="config-panel" onSubmit={testConnection} aria-busy={connectionState === "testing"}>
      <fieldset>
        <legend>选择模型服务</legend>
        <div className="provider-options">
          {(["openai", "anthropic"] as const).map((item) => (
            <label className="provider-option" key={item}>
              <input
                type="radio"
                name="provider"
                value={item}
                checked={provider === item}
                onChange={() => updateProvider(item)}
              />
              <span>{item === "openai" ? "OpenAI" : "Anthropic"}</span>
            </label>
          ))}
        </div>
      </fieldset>

      <div className="field-group">
        <label htmlFor="provider-base-url">Base URL</label>
        <input id="provider-base-url" type="url" value={baseUrl} onChange={(event) => updateConnectionField("baseUrl", event.target.value)} placeholder="https://api.example.com/v1" autoComplete="off" spellCheck={false} />
        <p className="privacy-note">支持包含或省略末尾 /v1；需与所选 Provider 协议兼容。</p>
      </div>

      <div className="field-group">
        <label htmlFor="provider-model">Model</label>
        <input id="provider-model" type="text" value={model} onChange={(event) => updateConnectionField("model", event.target.value)} placeholder="模型名称" autoComplete="off" spellCheck={false} />
      </div>

      <div className="field-group">
        <div className="label-row">
          <label htmlFor={keyInputId}>API Key</label>
          <button className="quiet-button" type="button" onClick={() => setShowKey((value) => !value)}>
            {showKey ? "隐藏" : "显示"}
          </button>
        </div>
        <input
          id={keyInputId}
          type={showKey ? "text" : "password"}
          autoComplete="off"
          spellCheck={false}
          value={apiKey}
          onChange={(event) => updateKey(event.target.value)}
          placeholder="仅保存在当前标签页"
          aria-describedby="key-note connection-status"
        />
        <p id="key-note" className="privacy-note">
          Key 不写入账号、聊天记录或服务端存储；关闭标签页后清除。
        </p>
      </div>

      <div id="connection-status" className={`status status-${connectionState}`} role="status" aria-live="polite">
        <span className="status-mark" aria-hidden="true" />
        <span>{message}</span>
      </div>

      <button className="primary-button" type="submit" disabled={connectionState === "testing"}>
        {connectionState === "testing" ? "正在测试连接…" : "测试连接"}
      </button>
    </form>
  );
}
