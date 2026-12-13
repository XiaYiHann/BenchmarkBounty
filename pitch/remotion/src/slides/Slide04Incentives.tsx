import React from "react";
import { useCurrentFrame } from "remotion";
import { COLORS, FONTS, SlideFrame, springProgress } from "../theme";

export const SLIDE_04_DURATION = 180;

const STEPS = [
  {
    num: "01",
    en: "Publish",
    zh: "开放发布",
    desc: "任何人发布 Benchmark、评测契约与悬赏预算",
  },
  {
    num: "02",
    en: "Challenge",
    zh: "竞争挑战",
    desc: "全球 Miner 竞争发现有效评测缺陷与反例",
  },
  {
    num: "03",
    en: "Verify",
    zh: "验证仲裁",
    desc: "Validator 复算证据、根因去重与账本结算",
  },
  {
    num: "04",
    en: "Improve",
    zh: "迭代修复",
    desc: "开发者修复评分问题并发布新版本 v2",
  },
  {
    num: "05",
    en: "Certify",
    zh: "版本认证",
    desc: "通过独立双审全量复核，签发可撤销版本认证",
  },
  {
    num: "06",
    en: "Use & Trade",
    zh: "使用与商业化",
    desc: "AI 开发者与买家采用评测，Creator 获得商业收入",
  },
];

export const Slide04Incentives: React.FC = () => {
  const frame = useCurrentFrame();
  const headP = springProgress(frame, 4);
  const gridP = springProgress(frame, 18);
  const noteP = springProgress(frame, 40);

  return (
    <SlideFrame
      dark
      sectionCode="04 / 07"
      sectionLabel="SOLUTION · BENCHMARK INTEGRITY SUBNET"
      rightLabel="CHALLENGE · AUDIT · CERTIFICATION"
      footerLeft="认证基于可验证的审计证据而非“长期无人报错”；证书严格限定于版本与范围，不意味着不存在其他缺陷"
      footerRight="EthanXIA"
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
            Benchmark Integrity Subnet
          </div>
          <div
            style={{
              fontSize: 24,
              color: COLORS.darkSub,
              marginTop: 10,
            }}
          >
            开放的 6 步质量保障闭环 — 将“发现漏洞、独立审计、修复复核、版本认证”做成持续运转的 Bittensor 子网。
          </div>
        </div>

        {/* 2x3 Lifecycle Grid */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(3, 1fr)",
            gap: 20,
            opacity: gridP,
            transform: `translateY(${(1 - gridP) * 14}px)`,
          }}
        >
          {STEPS.map((st, idx) => (
            <div
              key={st.num}
              style={{
                background: COLORS.darkSurface,
                border: `1px solid ${
                  idx >= 4 ? COLORS.cobalt : COLORS.darkBorder
                }`,
                borderTop: `3px solid ${
                  idx === 5
                    ? COLORS.pass
                    : idx >= 4
                    ? COLORS.cobalt
                    : COLORS.darkBorderStrong
                }`,
                borderRadius: 3,
                padding: "26px 26px",
                minHeight: 220,
                display: "flex",
                flexDirection: "column",
                justifyContent: "space-between",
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
                    fontSize: 34,
                    fontWeight: 800,
                    color: COLORS.cobalt,
                  }}
                >
                  {st.num}
                </span>
                <span
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 15,
                    fontWeight: 700,
                    color: COLORS.darkMuted,
                    textTransform: "uppercase",
                  }}
                >
                  {st.en}
                </span>
              </div>

              <div>
                <div
                  style={{
                    fontSize: 30,
                    fontWeight: 800,
                    color: COLORS.darkInk,
                    marginTop: 10,
                  }}
                >
                  {st.zh}
                </div>
                <div
                  style={{
                    fontSize: 19,
                    color: COLORS.darkSub,
                    lineHeight: 1.48,
                    marginTop: 8,
                  }}
                >
                  {st.desc}
                </div>
              </div>
            </div>
          ))}
        </div>

        <div
          style={{
            background: COLORS.darkField,
            border: `1px solid ${COLORS.darkBorder}`,
            borderRadius: 3,
            padding: "18px 26px",
            opacity: noteP,
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            fontSize: 20,
          }}
        >
          <span style={{ color: COLORS.darkInk, fontWeight: 700 }}>
            两层竞争：AI 在 Benchmark 上竞争真实智能，Benchmark 在可信度与实用价值上竞争采用。
          </span>
          <span
            style={{
              fontFamily: FONTS.mono,
              fontSize: 15,
              color: COLORS.cobalt,
              fontWeight: 700,
              whiteSpace: "nowrap",
              marginLeft: 20,
            }}
          >
            V1 → V2 AFFINE-STYLE LOOP
          </span>
        </div>
      </div>
    </SlideFrame>
  );
};
