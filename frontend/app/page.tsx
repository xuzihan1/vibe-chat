import { VibeChatFlow } from "@/components/vibechat-flow";

export default function Home() {
  return (
    <main className="tide-shell">
      <div className="ambient ambient-amber" aria-hidden="true" />
      <div className="ambient ambient-teal" aria-hidden="true" />
      <section className="hero" aria-labelledby="page-title">
        <p className="eyebrow">VIBECHAT · 情绪潮汐</p>
        <h1 id="page-title">先让此刻，被轻轻接住</h1>
        <p className="lede">
          配置只留在当前标签页。验证通过后，你才会进入表达与匹配流程。
        </p>
        <VibeChatFlow />
      </section>
    </main>
  );
}
