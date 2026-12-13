import React from "react";
import { useCurrentFrame } from "remotion";
import { COLORS, FONTS, SlideFrame, springProgress } from "../theme";

export const SLIDE_01_DURATION = 180;

const PRINCIPLES = [
  "Anyone can build.",
  "Anyone can challenge.",
  "Anyone can prove.",
  "Anyone can evaluate.",
];

const STACK = [
  { name: "Lium · SN51", role: "Compute", zh: "让每个人获得算力" },
  { name: "Chutes · SN64", role: "Inference", zh: "让每个人使用推理" },
  { name: "Affine · SN120", role: "Training", zh: "让更多人参与模型改进" },
  {
    name: "Benchmark Bounty",
    role: "Evaluation Integrity",
    zh: "让每个人获得可信评测",
    highlight: true,
  },
];

export const Slide01Hook: React.FC = () => {
  const frame = useCurrentFrame();
  const titleP = springProgress(frame, 4);
  const prinP = springProgress(frame, 18);
  const stackP = springProgress(frame, 36);

  return (
    <SlideFrame
      dark
      sectionCode="01 / 07"
      sectionLabel="BENCHMARK BOUNTY / BITTENSOR"
      rightLabel="THE INTEGRITY SUBNET FOR THE BENCHMARK ECONOMY"
      footerLeft="Proof of Intelligence: AI Ideathon · Track 1 Build a Subnet · github.com/XiaYiHann/BenchmarkBounty"
      footerRight="EthanXIA"
    >
      <div
        style={{
          flex: 1,
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          paddingTop: 18,
          paddingBottom: 4,
        }}
      >
        <div
          style={{
            opacity: titleP,
            transform: `translateY(${(1 - titleP) * 18}px)`,
          }}
        >
          <div
            style={{
              fontFamily: FONTS.mono,
              fontSize: 17,
              fontWeight: 700,
              letterSpacing: "0.16em",
              textTransform: "uppercase",
              color: COLORS.cobalt,
              marginBottom: 18,
            }}
          >
            BUILD. CHALLENGE. VERIFY.
          </div>

          <div
            style={{
              fontSize: 108,
              fontWeight: 800,
              lineHeight: 0.98,
              letterSpacing: "-0.04em",
              color: COLORS.darkInk,
            }}
          >
            Benchmark Bounty
          </div>

          <div
            style={{
              fontSize: 54,
              fontWeight: 700,
              lineHeight: 1.15,
              letterSpacing: "-0.025em",
              color: COLORS.darkInk,
              marginTop: 16,
            }}
          >
            Trusted Evaluation for{" "}
            <span style={{ color: COLORS.cobalt }}>Everyone.</span>
          </div>

          <div
            style={{
              fontSize: 27,
              color: COLORS.darkSub,
              marginTop: 16,
              borderLeft: `3px solid ${COLORS.cobalt}`,
              paddingLeft: 20,
            }}
          >
            让每一种智能需求，都有值得信任的评测标准。
          </div>
        </div>

        {/* 4 Openness Principles */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(4, 1fr)",
            gap: 18,
            opacity: prinP,
            transform: `translateY(${(1 - prinP) * 12}px)`,
          }}
        >
          {PRINCIPLES.map((line, idx) => (
            <div
              key={line}
              style={{
                background: COLORS.darkSurface,
                border: `1px solid ${COLORS.darkBorder}`,
                borderTop: `3px solid ${COLORS.cobalt}`,
                borderRadius: 3,
                padding: "20px 22px",
              }}
            >
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 13,
                  color: COLORS.darkMuted,
                  fontWeight: 700,
                  marginBottom: 8,
                }}
              >
                0{idx + 1}
              </div>
              <div
                style={{
                  fontSize: 24,
                  fontWeight: 700,
                  color: COLORS.darkInk,
                }}
              >
                {line}
              </div>
            </div>
          ))}
        </div>

        {/* Bittensor Commodity Stack */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(4, 1fr)",
            gap: 18,
            opacity: stackP,
            borderTop: `1px solid ${COLORS.darkBorder}`,
            paddingTop: 18,
          }}
        >
          {STACK.map((s) => (
            <div
              key={s.name}
              style={{
                padding: "16px 18px",
                borderRadius: 3,
                background: s.highlight ? COLORS.cobaltSoft : COLORS.darkSurface,
                border: `1px solid ${
                  s.highlight ? COLORS.cobalt : COLORS.darkBorder
                }`,
              }}
            >
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "baseline",
                }}
              >
                <span
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 16,
                    fontWeight: 800,
                    color: COLORS.darkInk,
                  }}
                >
                  {s.name}
                </span>
                <span
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 13,
                    fontWeight: 700,
                    color: s.highlight ? COLORS.cobalt : COLORS.darkMuted,
                  }}
                >
                  {s.role}
                </span>
              </div>
              <div
                style={{
                  fontSize: 16,
                  color: s.highlight ? COLORS.darkInk : COLORS.darkSub,
                  marginTop: 8,
                }}
              >
                {s.zh}
              </div>
            </div>
          ))}
        </div>
      </div>
    </SlideFrame>
  );
};
