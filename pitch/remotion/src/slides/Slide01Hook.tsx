import React from "react";
import { useCurrentFrame } from "remotion";
import {
  COLORS,
  FONTS,
  Reveal,
  SlideFrame,
  easeOutCubic,
  springProgress,
} from "../theme";
import { VSR_HOOK } from "../data";

export const SLIDE_01_DURATION = 70;

export const Slide01Hook: React.FC = () => {
  const frame = useCurrentFrame();

  const pBrand = springProgress(frame, 1);
  const pHeadline = springProgress(frame, 6);
  const pSub = springProgress(frame, 14);
  const pSpecimen = springProgress(frame, 16);
  const pDiffHighlight = easeOutCubic(frame, 26, 42);
  const pFlip = springProgress(frame, 42);
  const pArrow = easeOutCubic(frame, 38, 54);

  return (
    <SlideFrame
      dark
      sectionCode="01 / COVER"
      sectionLabel="赛道一 · Build a Subnet / 数据与模型评估"
      rightLabel="EthanXIA"
      footerLeft="VSR 原档案采用字符串初筛，本例为验证机制的首个案例，仅对比最终答案的数值规则，无官方榜单或作弊指控。"
      footerRight="MATH-500 · M266 · Qwen2.5-7B-Instruct"
    >
      <div
        style={{
          display: "grid",
          gridTemplateColumns: "1.08fr 0.92fr",
          gap: 60,
          height: "100%",
          alignItems: "center",
        }}
      >
        {/* Left Brand Cover Column */}
        <div style={{ display: "flex", flexDirection: "column", gap: 24 }}>
          <Reveal progress={pBrand} offsetY={16}>
            <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
              <div style={{ display: "inline-flex", alignItems: "center", gap: 14 }}>
                <span
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 21,
                    fontWeight: 800,
                    letterSpacing: "0.06em",
                    color: COLORS.forestDeep,
                    background: COLORS.limeBright,
                    padding: "6px 15px",
                    borderRadius: 6,
                  }}
                >
                  Benchmark Bounty
                </span>
                <span
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 19,
                    fontWeight: 700,
                    color: COLORS.forestSub,
                  }}
                >
                  EthanXIA
                </span>
              </div>

              <div
                style={{
                  fontSize: 38,
                  fontWeight: 800,
                  letterSpacing: "-0.02em",
                  color: COLORS.lime,
                  lineHeight: 1.2,
                }}
              >
                Benchmark 社区认证与激励子网
              </div>
            </div>
          </Reveal>

          <Reveal progress={pHeadline} offsetY={34}>
            <h1
              style={{
                margin: 0,
                fontSize: 80,
                fontWeight: 800,
                lineHeight: 1.04,
                letterSpacing: "-0.04em",
                color: COLORS.white,
              }}
            >
              Who benchmarks
              <br />
              the <span style={{ color: COLORS.lime }}>benchmarks?</span>
            </h1>
          </Reveal>

          <Reveal progress={pSub} offsetY={22}>
            <div
              style={{
                borderLeft: `4px solid ${COLORS.lime}`,
                paddingLeft: 24,
                display: "flex",
                flexDirection: "column",
                gap: 12,
              }}
            >
              <div
                style={{
                  fontSize: 34,
                  fontWeight: 800,
                  lineHeight: 1.3,
                  color: COLORS.white,
                }}
              >
                悬赏买审计，认证靠证据
              </div>
              <div
                style={{
                  fontSize: 23,
                  lineHeight: 1.54,
                  color: COLORS.forestSub,
                  maxWidth: 790,
                }}
              >
                社区矿工竞争查错与独立复核，发现问题与认真复核都能得到报酬。MATH-500 是这套验证机制的首个公开案例。
              </div>
            </div>
          </Reveal>

          <Reveal progress={pSub} offsetY={14}>
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 16,
                paddingTop: 10,
                borderTop: `1px solid ${COLORS.forestBorder}`,
                fontSize: 19,
                color: COLORS.forestMuted,
              }}
            >
              <span style={{ fontWeight: 700, color: COLORS.white }}>
                赛道一 · Build a Subnet / 数据与模型评估
              </span>
              <span style={{ color: COLORS.forestBorder }}>|</span>
              <span style={{ fontFamily: FONTS.mono, color: COLORS.lime }}>
                EthanXIA
              </span>
            </div>
          </Reveal>
        </div>

        {/* Right First-Case Real Evidence Specimen */}
        <Reveal progress={pSpecimen} offsetY={32}>
          <div
            style={{
              background: COLORS.forestDark,
              border: `1.5px solid ${COLORS.forestBorder}`,
              borderRadius: 16,
              padding: "32px 38px",
              display: "flex",
              flexDirection: "column",
              gap: 22,
              boxShadow: "0 24px 64px rgba(0, 0, 0, 0.35)",
            }}
          >
            {/* Specimen Header */}
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                borderBottom: `1px solid ${COLORS.forestBorder}`,
                paddingBottom: 14,
              }}
            >
              <div>
                <div
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 16,
                    fontWeight: 800,
                    color: COLORS.lime,
                    letterSpacing: "0.07em",
                  }}
                >
                  首个验证案例 · VSR MATH-500
                </div>
                <div
                  style={{
                    fontSize: 25,
                    fontWeight: 800,
                    color: COLORS.white,
                    marginTop: 5,
                  }}
                >
                  16 次最终答案都对，为什么初筛给了零分？
                </div>
              </div>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 17,
                  color: COLORS.forestMuted,
                  textAlign: "right",
                  flexShrink: 0,
                  marginLeft: 14,
                }}
              >
                {VSR_HOOK.recordId}
                <br />
                16 samples
              </div>
            </div>

            {/* Problem Statement */}
            <div
              style={{
                fontSize: 23,
                lineHeight: 1.46,
                color: COLORS.forestSub,
              }}
            >
              「{VSR_HOOK.questionZh}」
            </div>

            {/* Exact LaTeX String Diff */}
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "1fr 1fr",
                gap: 18,
              }}
            >
              <div
                style={{
                  background: COLORS.forestDeep,
                  border: `1px solid ${COLORS.forestBorder}`,
                  borderRadius: 10,
                  padding: "18px 20px",
                }}
              >
                <div
                  style={{
                    fontSize: 17,
                    color: COLORS.forestMuted,
                    marginBottom: 9,
                    fontWeight: 600,
                  }}
                >
                  模型最终答案（16 次一致）
                </div>
                <div
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 31,
                    fontWeight: 800,
                    color: COLORS.white,
                    letterSpacing: "-0.02em",
                    whiteSpace: "nowrap",
                  }}
                >
                  \frac{"{33}{100}"}
                </div>
              </div>

              <div
                style={{
                  background: COLORS.forestDeep,
                  border: `1.5px solid rgba(202, 255, 133, ${0.25 + 0.5 * pDiffHighlight})`,
                  borderRadius: 10,
                  padding: "18px 20px",
                }}
              >
                <div
                  style={{
                    fontSize: 17,
                    color: COLORS.forestMuted,
                    marginBottom: 9,
                    fontWeight: 600,
                  }}
                >
                  题库参考答案
                </div>
                <div
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 31,
                    fontWeight: 800,
                    color: COLORS.white,
                    letterSpacing: "-0.02em",
                    whiteSpace: "nowrap",
                  }}
                >
                  \
                  <span
                    style={{
                      display: "inline-block",
                      background: `rgba(202, 255, 133, ${pDiffHighlight})`,
                      color:
                        pDiffHighlight > 0.5
                          ? COLORS.forestDeep
                          : COLORS.lime,
                      borderRadius: 5,
                      padding: "0 5px",
                      marginRight: 1,
                    }}
                  >
                    d
                  </span>
                  frac{"{33}{100}"}
                </div>
              </div>
            </div>

            {/* Single-character difference annotation */}
            <div
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                padding: "12px 18px",
                borderRadius: 8,
                background: "rgba(202, 255, 133, 0.08)",
                border: "1px solid rgba(202, 255, 133, 0.22)",
                opacity: pDiffHighlight,
              }}
            >
              <span style={{ fontSize: 20, color: COLORS.forestSub }}>
                仅差一个 LaTeX 排版前缀{" "}
                <code
                  style={{
                    fontFamily: FONTS.mono,
                    color: COLORS.lime,
                    fontWeight: 800,
                  }}
                >
                  d
                </code>
              </span>
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 20,
                  fontWeight: 700,
                  color: COLORS.lime,
                }}
              >
                精确数值相同 = {VSR_HOOK.exactValue}
              </span>
            </div>

            {/* Verdict Flip */}
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "1fr 72px 1fr",
                alignItems: "center",
                borderTop: `1px solid ${COLORS.forestBorder}`,
                paddingTop: 20,
              }}
            >
              <div>
                <div
                  style={{
                    fontSize: 18,
                    color: COLORS.forestMuted,
                    fontWeight: 600,
                  }}
                >
                  字符串初筛给分
                </div>
                <div
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 60,
                    fontWeight: 800,
                    color: COLORS.terracottaGlow,
                    lineHeight: 1.08,
                    fontVariantNumeric: "tabular-nums",
                  }}
                >
                  {VSR_HOOK.stringScore}
                </div>
              </div>

              <svg width="72" height="36" viewBox="0 0 72 36">
                <line
                  x1="6"
                  y1="18"
                  x2={6 + 52 * pArrow}
                  y2="18"
                  stroke={COLORS.lime}
                  strokeWidth="3.5"
                  strokeLinecap="round"
                />
                <polyline
                  points="46,8 60,18 46,28"
                  fill="none"
                  stroke={COLORS.lime}
                  strokeWidth="3.5"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  opacity={pArrow > 0.75 ? 1 : 0}
                />
              </svg>

              <div
                style={{
                  textAlign: "right",
                  opacity: pFlip,
                  transform: `translate3d(0, ${(1 - pFlip) * 14}px, 0)`,
                }}
              >
                <div
                  style={{
                    fontSize: 18,
                    color: COLORS.lime,
                    fontWeight: 700,
                  }}
                >
                  精确数值复核
                </div>
                <div
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 60,
                    fontWeight: 800,
                    color: COLORS.limeBright,
                    lineHeight: 1.08,
                    fontVariantNumeric: "tabular-nums",
                  }}
                >
                  {VSR_HOOK.exactScore}
                </div>
              </div>
            </div>
          </div>
        </Reveal>
      </div>
    </SlideFrame>
  );
};
