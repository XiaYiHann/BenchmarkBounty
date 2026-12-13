import React from "react";
import { useCurrentFrame } from "remotion";
import { COLORS, FONTS, SlideFrame, springProgress } from "../theme";

export const SLIDE_07_DURATION = 180;

const FLYWHEEL = [
  { num: "01", title: "开放供给", desc: "专家与社区持续发布垂直 Benchmark" },
  { num: "02", title: "可信认证", desc: "悬赏挑战 + 独立复核建立公信力" },
  { num: "03", title: "评测交易", desc: "AI 开发者证明能力、买家放心选型" },
  { num: "04", title: "商业反哺", desc: "评测服务收入反哺审计与更多评测" },
];

const SUMMARY = [
  { k: "Mission", v: "让每个人获得可信评测" },
  { k: "Commodity", v: "可验证的评测质量贡献" },
  { k: "Economics", v: "悬赏 · 审计报酬 · 评测服务收入 · 网络激励" },
  { k: "Vision", v: "The Benchmark Economy" },
];

export const Slide07Boundaries: React.FC = () => {
  const frame = useCurrentFrame();
  const headP = springProgress(frame, 4);
  const flyP = springProgress(frame, 18);
  const sumP = springProgress(frame, 36);
  const endP = springProgress(frame, 50);

  return (
    <SlideFrame
      dark
      sectionCode="07 / 07"
      sectionLabel="VISION · THE BENCHMARK ECONOMY"
      rightLabel="TRUSTED EVALUATION FOR EVERYONE"
      footerLeft="当前已完成限定范围质量保障原型；真实商业交易、广泛社区认可与长期网络激励待试点验证"
      footerRight="github.com/XiaYiHann/BenchmarkBounty · EthanXIA"
    >
      <div
        style={{
          flex: 1,
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          paddingTop: 10,
        }}
      >
        <div
          style={{
            opacity: headP,
            transform: `translateY(${(1 - headP) * 14}px)`,
          }}
        >
          <div
            style={{
              fontSize: 60,
              fontWeight: 800,
              letterSpacing: "-0.03em",
              color: COLORS.darkInk,
              lineHeight: 1.08,
            }}
          >
            The <span style={{ color: COLORS.cobalt }}>Benchmark Economy</span>
          </div>
          <div
            style={{
              fontSize: 25,
              color: COLORS.darkSub,
              marginTop: 10,
            }}
          >
            为什么开发者愿意花钱让别人挑战自己？因为<b style={{ color: COLORS.darkInk }}>可信度本身就能创造商业价值</b>。
          </div>
        </div>

        {/* 4-Step Commercial Flywheel */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(4, 1fr)",
            gap: 20,
            opacity: flyP,
            transform: `translateY(${(1 - flyP) * 14}px)`,
          }}
        >
          {FLYWHEEL.map((step, i) => (
            <div
              key={step.num}
              style={{
                background: COLORS.darkSurface,
                border: `1px solid ${
                  i === 3 ? COLORS.cobalt : COLORS.darkBorder
                }`,
                borderTop: `3px solid ${COLORS.cobalt}`,
                borderRadius: 3,
                padding: "26px 24px",
              }}
            >
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  fontFamily: FONTS.mono,
                  fontSize: 14,
                  fontWeight: 700,
                  color: COLORS.cobalt,
                }}
              >
                <span>STEP {step.num}</span>
                <span>{i < 3 ? "→" : "↻"}</span>
              </div>
              <div
                style={{
                  fontSize: 30,
                  fontWeight: 800,
                  color: COLORS.darkInk,
                  marginTop: 14,
                }}
              >
                {step.title}
              </div>
              <div
                style={{
                  fontSize: 18,
                  color: COLORS.darkSub,
                  marginTop: 10,
                  lineHeight: 1.48,
                }}
              >
                {step.desc}
              </div>
            </div>
          ))}
        </div>

        {/* 2x2 Positioning Matrix */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr",
            gap: 16,
            opacity: sumP,
          }}
        >
          {SUMMARY.map((item) => (
            <div
              key={item.k}
              style={{
                background: COLORS.darkField,
                border: `1px solid ${COLORS.darkBorder}`,
                borderRadius: 3,
                padding: "16px 22px",
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                gap: 16,
              }}
            >
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 14,
                  fontWeight: 700,
                  color: COLORS.cobalt,
                  textTransform: "uppercase",
                  letterSpacing: "0.08em",
                }}
              >
                {item.k}
              </span>
              <span
                style={{
                  fontSize: 20,
                  fontWeight: 700,
                  color: COLORS.darkInk,
                  textAlign: "right",
                }}
              >
                {item.v}
              </span>
            </div>
          ))}
        </div>

        {/* Closing Lockup */}
        <div
          style={{
            background: COLORS.darkSurface,
            border: `1px solid ${COLORS.cobalt}`,
            borderRadius: 3,
            padding: "22px 30px",
            opacity: endP,
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
          }}
        >
          <div>
            <div
              style={{
                fontSize: 34,
                fontWeight: 800,
                color: COLORS.darkInk,
                letterSpacing: "-0.02em",
              }}
            >
              Benchmark Bounty ·{" "}
              <span style={{ color: COLORS.cobalt }}>
                Trusted Evaluation for Everyone.
              </span>
            </div>
            <div style={{ fontSize: 18, color: COLORS.darkSub, marginTop: 4 }}>
              Lium 让算力成为商品 · Chutes 让推理成为商品 · Affine 让训练成为商品 · Benchmark Bounty 让可信评测成为商品
            </div>
          </div>
          <div
            style={{
              fontFamily: FONTS.mono,
              fontSize: 16,
              fontWeight: 700,
              color: COLORS.pass,
              whiteSpace: "nowrap",
              marginLeft: 24,
            }}
          >
            D × I × U
          </div>
        </div>
      </div>
    </SlideFrame>
  );
};
