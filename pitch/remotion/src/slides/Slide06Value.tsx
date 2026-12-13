import React from "react";
import { useCurrentFrame } from "remotion";
import { COLORS, FONTS, Reveal, SlideFrame, springProgress } from "../theme";
import { TOP_SUBNETS } from "../data";

export const SLIDE_06_DURATION = 68;

const STACK_LAYERS = [
  { num: "01", name: "Compute", sub: "让 AI 能运行", examples: "Lium · Targon", focus: false },
  { num: "02", name: "Training", sub: "让 AI 能力提升", examples: "Affine", focus: false },
  { num: "03", name: "Inference", sub: "让 AI 提供服务", examples: "Chutes · Engy", focus: false },
  { num: "04", name: "Evaluation", sub: "让 AI 能力被衡量", examples: "Benchmark 生态", focus: false },
  { num: "05", name: "Evaluation Integrity", sub: "让衡量结果值得信任", examples: "Benchmark Bounty", focus: true },
] as const;

export const Slide06Value: React.FC = () => {
  const frame = useCurrentFrame();
  const pTitle = springProgress(frame, 1);
  const pStack = springProgress(frame, 8);
  const pTable = springProgress(frame, 16);

  return (
    <SlideFrame
      dark={false}
      sectionCode="06 / BITTENSOR POSITIONING"
      sectionLabel="TOP-6 SUBNET BENCHMARKING · 5-LAYER AI INDUSTRY STACK"
      rightLabel="TAOSTATS 2026-12-13"
      footerLeft="来源：2026-12-13 Taostats 市值快照（市值不等于商业收入或盈利能力），未穷举生态，不主张为唯一评测项目。"
      footerRight="服务其他子网，而非仅仅竞争"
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
                color: COLORS.paperInk,
              }}
            >
              在 Bittensor 头部生态中的位置：
              <span style={{ color: COLORS.cobalt }}>把可信评测商品化</span>
            </h2>
            <span style={{ fontFamily: FONTS.mono, fontSize: 16, fontWeight: 700, color: COLORS.paperMuted }}>
              Lium (算力) · Chutes (推理) · Affine (训练) · Benchmark Bounty (评测信任)
            </span>
          </div>
        </Reveal>

        {/* 5-Layer AI Industry Stack */}
        <Reveal progress={pStack} offsetY={12}>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(5, 1fr)", gap: 14 }}>
            {STACK_LAYERS.map((l) => (
              <div
                key={l.num}
                style={{
                  background: l.focus ? COLORS.inkAction : COLORS.paperCard,
                  color: l.focus ? COLORS.inkActionFg : COLORS.paperInk,
                  border: l.focus ? `2px solid ${COLORS.inkAction}` : `1px solid ${COLORS.paperBorderStrong}`,
                  borderRadius: 3,
                  padding: "16px 18px",
                }}
              >
                <div style={{ fontFamily: FONTS.mono, fontSize: 13, fontWeight: 700, color: l.focus ? COLORS.cobaltLight : COLORS.paperMuted, marginBottom: 4 }}>
                  LAYER {l.num}
                </div>
                <div style={{ fontSize: 21, fontWeight: 800, marginBottom: 4 }}>{l.name}</div>
                <div style={{ fontSize: 15.5, color: l.focus ? "#cbd4dc" : COLORS.paperSub, marginBottom: 8 }}>
                  {l.sub}
                </div>
                <div style={{ fontFamily: FONTS.mono, fontSize: 14.5, fontWeight: 700, color: l.focus ? "#ffffff" : COLORS.cobalt }}>
                  {l.examples}
                </div>
              </div>
            ))}
          </div>
        </Reveal>

        {/* Clean Top-6 Subnet Benchmarking Table */}
        <Reveal progress={pTable} offsetY={14}>
          <div
            style={{
              background: COLORS.paperCard,
              border: `1px solid ${COLORS.paperBorderStrong}`,
              borderTop: `2px solid ${COLORS.paperInk}`,
              borderRadius: 3,
              padding: "16px 24px",
            }}
          >
            <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 17.5 }}>
              <thead>
                <tr style={{ borderBottom: `2px solid ${COLORS.paperInk}`, fontFamily: FONTS.mono, fontSize: 14, color: COLORS.paperMuted, textAlign: "left" }}>
                  <th style={{ padding: "8px 0", width: 220 }}>子网 / 项目</th>
                  <th style={{ padding: "8px 10px", textAlign: "right", width: 150 }}>市值 (Taostats)</th>
                  <th style={{ padding: "8px 14px", width: 220 }}>核心商品</th>
                  <th style={{ padding: "8px 14px" }}>商业收入参考</th>
                  <th style={{ padding: "8px 0", textAlign: "right", width: 230 }}>对我们的借鉴</th>
                </tr>
              </thead>
              <tbody>
                {TOP_SUBNETS.map((s) => (
                  <tr
                    key={s.name}
                    style={{
                      borderBottom: `1px solid ${COLORS.paperBorder}`,
                      background: s.focus ? COLORS.cobaltSoft : "transparent",
                      fontWeight: s.focus ? 800 : 500,
                    }}
                  >
                    <td style={{ padding: "11px 0", fontFamily: FONTS.mono, fontWeight: 700, color: s.focus ? COLORS.cobalt : COLORS.paperInk }}>
                      {s.name}
                    </td>
                    <td style={{ padding: "11px 10px", textAlign: "right", fontFamily: FONTS.mono, color: s.focus ? COLORS.paperMuted : COLORS.paperInk }}>
                      {s.mcap}
                    </td>
                    <td style={{ padding: "11px 14px", fontFamily: FONTS.mono, color: s.focus ? COLORS.cobalt : COLORS.paperSub }}>
                      {s.commodity}
                    </td>
                    <td style={{ padding: "11px 14px", color: COLORS.paperSub }}>{s.revenue}</td>
                    <td style={{ padding: "11px 0", textAlign: "right", color: s.focus ? COLORS.cobalt : COLORS.paperInk, fontWeight: 700 }}>
                      {s.lesson}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Reveal>
      </div>
    </SlideFrame>
  );
};
