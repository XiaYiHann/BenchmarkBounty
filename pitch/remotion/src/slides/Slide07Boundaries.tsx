import React from "react";
import { useCurrentFrame } from "remotion";
import { BrandMark, COLORS, FONTS, Reveal, SlideFrame, springProgress } from "../theme";
import { BRAND, REPO_DISPLAY_URL } from "../data";

export const SLIDE_07_DURATION = 68;

const FACTORS = [
  {
    sym: "D",
    name: "真实需求 · Demand",
    status: "ALLOCATION GATE",
    proven: false,
    desc: "优先将稀缺 Miner 资源投向有真实需求、明确风险与悬赏预算的评测，拒绝刷无价值榜单。",
  },
  {
    sym: "I",
    name: "可信程度 · Integrity",
    status: "MVP PROVEN",
    proven: true,
    desc: "靠契约一致、证据复现、根因唯一、双审覆盖与可撤销凭证把关（AI Infra / Math / Retrieval 已跑通）。",
  },
  {
    sym: "U",
    name: "实际效用 · Utility",
    status: "NEXT PILOT",
    proven: false,
    desc: "认证范围不等于下游业务效果，实际选型价值由买方真实负载与复审回流验证。",
  },
] as const;

const HORIZONS = [
  { stage: "TODAY · MVP", title: "技术与审计闭环跑通", desc: "A100 AI Infra 8/8 反转、MATH-500 84 差异、Qwen3 留出集与三任务开发链 Yuma 读回。" },
  { stage: "NEXT · 外部试点", title: "验证付费与抗串谋", desc: "多验证者交叉抽样、同预算外部客户对照试点，实测单位根因成本与付费意愿。" },
  { stage: "FUTURE · 评测商品化", title: "可信评测资产复利", desc: "评测报告与认证版本在多模型/多客户间复用，形成按次评测服务收入回流。" },
] as const;

export const Slide07Boundaries: React.FC = () => {
  const frame = useCurrentFrame();
  const pTitle = springProgress(frame, 1);
  const pFormula = springProgress(frame, 8);
  const pRoad = springProgress(frame, 18);
  const pFinale = springProgress(frame, 28);

  return (
    <SlideFrame
      dark
      sectionCode="07 / ECONOMIC MODEL & VISION"
      sectionLabel="VALUE FRAMEWORK (D × I × U) · HONEST ROADMAP · BRAND FINALE"
      rightLabel="EthanXIA"
      footerLeft="Economic Value ∝ D × I × U 为价值分析框架，非当前已实现奖励公式；商业闭环与成熟收入尚待后续试点验证。"
      footerRight="按 D 打开本地演示 · 127.0.0.1:8519"
    >
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          height: "100%",
        }}
      >
        <Reveal progress={pTitle} offsetY={14}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
            <h2
              style={{
                margin: 0,
                fontSize: 48,
                fontWeight: 800,
                letterSpacing: "-0.035em",
                lineHeight: 1.12,
                color: COLORS.darkInk,
              }}
            >
              长期经济闭环：
              <span style={{ fontFamily: FONTS.mono, color: COLORS.cobaltLight }}>
                Economic Value ∝ D × I × U
              </span>
            </h2>
            <span style={{ fontFamily: FONTS.mono, fontSize: 15, color: COLORS.darkMuted }}>
              价值分析框架 · 防止无意义刷审计
            </span>
          </div>
        </Reveal>

        {/* Three Multiplicative Pillars */}
        <Reveal progress={pFormula} offsetY={14}>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 22 }}>
            {FACTORS.map((f) => (
              <div
                key={f.sym}
                style={{
                  background: COLORS.darkSurface,
                  border: f.proven ? `1.5px solid ${COLORS.passLight}` : `1px solid ${COLORS.darkBorderStrong}`,
                  borderRadius: 3,
                  padding: "20px 24px",
                  display: "flex",
                  flexDirection: "column",
                  gap: 10,
                }}
              >
                <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
                  <span style={{ fontFamily: FONTS.mono, fontSize: 34, fontWeight: 800, color: f.proven ? COLORS.passLight : COLORS.cobaltLight }}>
                    {f.sym}
                  </span>
                  <span
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: 13,
                      fontWeight: 700,
                      padding: "3px 8px",
                      borderRadius: 2,
                      border: `1px solid ${f.proven ? COLORS.passLight : COLORS.darkBorderStrong}`,
                      color: f.proven ? COLORS.passLight : COLORS.darkSub,
                    }}
                  >
                    {f.status}
                  </span>
                </div>
                <div style={{ fontSize: 22, fontWeight: 800, color: COLORS.darkInk }}>{f.name}</div>
                <div style={{ fontSize: 17.5, color: COLORS.darkSub, lineHeight: 1.48 }}>{f.desc}</div>
              </div>
            ))}
          </div>
        </Reveal>

        {/* 3-Stage Honest Roadmap */}
        <Reveal progress={pRoad} offsetY={12}>
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(3, 1fr)",
              gap: 22,
              borderTop: `1px solid ${COLORS.darkBorderStrong}`,
              paddingTop: 18,
            }}
          >
            {HORIZONS.map((h, i) => (
              <div key={h.stage}>
                <div style={{ fontFamily: FONTS.mono, fontSize: 14, fontWeight: 700, color: i === 0 ? COLORS.passLight : COLORS.darkMuted, marginBottom: 6 }}>
                  {h.stage}
                </div>
                <div style={{ fontSize: 21, fontWeight: 800, color: COLORS.darkInk, marginBottom: 4 }}>
                  {h.title}
                </div>
                <div style={{ fontSize: 16.5, color: COLORS.darkSub, lineHeight: 1.45 }}>
                  {h.desc}
                </div>
              </div>
            ))}
          </div>
        </Reveal>

        {/* Crisp Monochrome Finale Banner */}
        <Reveal progress={pFinale} offsetY={12}>
          <div
            style={{
              background: COLORS.darkSurface,
              border: `1.5px solid ${COLORS.darkInk}`,
              borderRadius: 3,
              padding: "22px 32px",
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              gap: 24,
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
              <BrandMark size={54} inverted />
              <div>
                <div style={{ fontSize: 38, fontWeight: 800, color: COLORS.darkInk, letterSpacing: "-0.03em", lineHeight: 1.08 }}>
                  {BRAND.sloganEn}
                </div>
                <div style={{ fontSize: 18, color: COLORS.darkSub, marginTop: 6 }}>
                  {BRAND.sloganZh} · Benchmark Bounty · {BRAND.author}
                </div>
              </div>
            </div>

            <div style={{ textAlign: "right", flexShrink: 0 }}>
              <div style={{ fontFamily: FONTS.mono, fontSize: 13, color: COLORS.darkMuted, letterSpacing: "0.08em", marginBottom: 5 }}>
                PUBLIC REPOSITORY &amp; ONE-LINE VERIFICATION
              </div>
              <div style={{ fontFamily: FONTS.mono, fontSize: 25, fontWeight: 800, color: COLORS.darkInk }}>
                {REPO_DISPLAY_URL}
              </div>
              <div style={{ fontFamily: FONTS.mono, fontSize: 14.5, color: COLORS.cobaltLight, marginTop: 5 }}>
                python -m subnet --verify evidence/infra/localnet.json
              </div>
            </div>
          </div>
        </Reveal>
      </div>
    </SlideFrame>
  );
};
