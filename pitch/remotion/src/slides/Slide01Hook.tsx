import React from "react";
import { useCurrentFrame } from "remotion";
import { COLORS, FONTS, Reveal, SlideFrame, springProgress } from "../theme";
import { BRAND } from "../data";

export const SLIDE_01_DURATION = 66;

const BENCH_LINE = [
  { name: "Lium · SN51", line: "Compute for everyone.", sub: "算力商品化", focus: false },
  { name: "Chutes · SN64", line: "Inference for everyone.", sub: "推理商品化", focus: false },
  { name: "Affine · SN120", line: "AI training for everyone.", sub: "模型改进商品化", focus: false },
  { name: "Benchmark Bounty", line: "Trusted Evaluation for Everyone.", sub: "可信评测商品化", focus: true },
] as const;

export const Slide01Hook: React.FC = () => {
  const frame = useCurrentFrame();
  const pTitle = springProgress(frame, 1);
  const pRight = springProgress(frame, 10);
  const pStrip = springProgress(frame, 20);

  return (
    <SlideFrame
      dark
      sectionCode="01 / COVER"
      sectionLabel="BITTENSOR TRACK 1 · BUILD A SUBNET · DATA & MODEL EVALUATION"
      rightLabel="EthanXIA"
      footerLeft="Benchmark Bounty — 通过开放竞争持续发现、验证并沉淀可信评测标准（本地开发链实证，无真实 TAO）。"
      footerRight="github.com/XiaYiHann/BenchmarkBounty"
    >
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          height: "100%",
        }}
      >
        {/* Upper 2-Column Editorial Hero */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1.18fr 0.82fr",
            gap: 64,
            alignItems: "start",
            paddingTop: 12,
          }}
        >
          <Reveal progress={pTitle} offsetY={16}>
            <div style={{ display: "flex", flexDirection: "column", gap: 20 }}>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 20,
                  fontWeight: 700,
                  color: COLORS.darkSub,
                  letterSpacing: "0.04em",
                }}
              >
                {BRAND.question}
              </div>

              <h1
                style={{
                  margin: 0,
                  fontSize: 82,
                  fontWeight: 800,
                  lineHeight: 1.03,
                  letterSpacing: "-0.042em",
                  color: COLORS.darkInk,
                }}
              >
                Trusted Evaluation
                <br />
                for <span style={{ color: COLORS.cobaltLight }}>Everyone.</span>
              </h1>

              <div
                style={{
                  fontSize: 32,
                  fontWeight: 700,
                  color: COLORS.darkInk,
                  marginTop: 4,
                }}
              >
                {BRAND.sloganZh}
              </div>

              <div
                style={{
                  fontSize: 22,
                  lineHeight: 1.55,
                  color: COLORS.darkSub,
                  maxWidth: 820,
                }}
              >
                像 Lium 把算力商品化、Chutes 把推理商品化、Affine 把模型改进商品化一样，
                Benchmark Bounty 把<b style={{ color: COLORS.darkInk }}>可信评测能力（Benchmark Integrity）</b>商品化。
              </div>
            </div>
          </Reveal>

          {/* Right: Four Openness Principles */}
          <Reveal progress={pRight} offsetY={16}>
            <div
              style={{
                borderTop: `2px solid ${COLORS.darkInk}`,
                borderBottom: `1px solid ${COLORS.darkBorderStrong}`,
                padding: "24px 0",
                display: "flex",
                flexDirection: "column",
                gap: 18,
              }}
            >
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 15,
                  fontWeight: 700,
                  color: COLORS.darkMuted,
                  letterSpacing: "0.08em",
                }}
              >
                FOUR OPENNESS PRINCIPLES · 四项开放原则
              </div>

              {BRAND.principles.map((p, idx) => (
                <div
                  key={p}
                  style={{
                    display: "flex",
                    alignItems: "baseline",
                    gap: 16,
                    paddingTop: idx > 0 ? 14 : 0,
                    borderTop: idx > 0 ? `1px dashed ${COLORS.darkBorder}` : "none",
                  }}
                >
                  <span
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: 16,
                      fontWeight: 700,
                      color: COLORS.cobaltLight,
                    }}
                  >
                    0{idx + 1}
                  </span>
                  <span
                    style={{
                      fontSize: 24,
                      fontWeight: 700,
                      color: COLORS.darkInk,
                      letterSpacing: "-0.015em",
                    }}
                  >
                    {p}
                  </span>
                </div>
              ))}

              <div
                style={{
                  marginTop: 8,
                  paddingTop: 14,
                  borderTop: `1px solid ${COLORS.darkBorder}`,
                  fontFamily: FONTS.mono,
                  fontSize: 16,
                  color: COLORS.darkSub,
                  display: "flex",
                  justifyContent: "space-between",
                }}
              >
                <span>AI Infra 8/8 反转 · MATH-500 84 误拒</span>
                <span style={{ color: COLORS.passLight }}>3 任务开发链 Yuma ✓</span>
              </div>
            </div>
          </Reveal>
        </div>

        {/* Bottom: 4-Column Bittensor Positioning Strip */}
        <Reveal progress={pStrip} offsetY={12}>
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(4, 1fr)",
              gap: 20,
              borderTop: `1px solid ${COLORS.darkBorderStrong}`,
              paddingTop: 22,
            }}
          >
            {BENCH_LINE.map((b) => (
              <div
                key={b.name}
                style={{
                  background: b.focus ? COLORS.darkSurface : "transparent",
                  border: b.focus
                    ? `1.5px solid ${COLORS.darkInk}`
                    : `1px solid ${COLORS.darkBorder}`,
                  borderRadius: 3,
                  padding: "18px 20px",
                }}
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    fontFamily: FONTS.mono,
                    fontSize: 15,
                    fontWeight: 700,
                    color: b.focus ? COLORS.cobaltLight : COLORS.darkMuted,
                    marginBottom: 8,
                  }}
                >
                  <span>{b.name}</span>
                  <span>{b.sub}</span>
                </div>
                <div
                  style={{
                    fontSize: 22,
                    fontWeight: 800,
                    color: b.focus ? COLORS.darkInk : COLORS.darkSub,
                    lineHeight: 1.25,
                  }}
                >
                  {b.line}
                </div>
              </div>
            ))}
          </div>
        </Reveal>
      </div>
    </SlideFrame>
  );
};
