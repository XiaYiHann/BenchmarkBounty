import React from "react";
import { useCurrentFrame } from "remotion";
import {
  BrandMark,
  COLORS,
  FONTS,
  Reveal,
  SlideFrame,
  easeOutCubic,
  springProgress,
} from "../theme";
import { HOLDOUT_RESULT, REPO_DISPLAY_URL } from "../data";

export const SLIDE_07_DURATION = 72;

export const Slide07Boundaries: React.FC = () => {
  const frame = useCurrentFrame();

  const pTitle = springProgress(frame, 1);
  const pScope = springProgress(frame, 10);
  const pStep1 = springProgress(frame, 18);
  const pArrow1 = easeOutCubic(frame, 22, 36);
  const pStep2 = springProgress(frame, 28);
  const pArrow2 = easeOutCubic(frame, 32, 46);
  const pStep3 = springProgress(frame, 38);
  const pBar = easeOutCubic(frame, 24, 56);
  const pFinale = springProgress(frame, 46);

  const d = HOLDOUT_RESULT;

  return (
    <SlideFrame
      dark
      sectionCode="07 / INDEPENDENT HOLDOUT"
      sectionLabel="QWEN3-8B · NEW GENERATIONS · DEDUPLICATED FRACTION SET"
      rightLabel="evidence/vsr/holdout.json"
      footerLeft="本地演示 · 模拟积分 · 无真实代币。独立复现数据见 evidence/vsr/holdout.json 与 answers.json。"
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
        {/* Top Title + Subtitle */}
        <Reveal progress={pTitle} offsetY={20}>
          <div>
            <h2
              style={{
                margin: 0,
                fontSize: 64,
                fontWeight: 800,
                letterSpacing: "-0.038em",
                lineHeight: 1.1,
                color: COLORS.white,
              }}
            >
              换一批新题，仍有{" "}
              <span style={{ color: COLORS.lime }}>
                {d.newlyAccepted} 份等值答案
              </span>
              被漏掉
            </h2>
            <div
              style={{
                fontSize: 26,
                fontWeight: 600,
                color: COLORS.forestSub,
                marginTop: 14,
                letterSpacing: "0.01em",
              }}
            >
              {d.model} 新生成 · 与 MATH-500 题面去重 · 定向选取分数题
            </div>
          </div>
        </Reveal>

        {/* Scope Funnel Strip: 256 题 -> 176 份可复核 */}
        <Reveal progress={pScope} offsetY={16}>
          <div
            style={{
              display: "flex",
              alignItems: "center",
              justifyContent: "space-between",
              padding: "20px 30px",
              borderRadius: 12,
              background: COLORS.forestDark,
              border: `1px solid ${COLORS.forestBorder}`,
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 42,
                  fontWeight: 800,
                  color: COLORS.white,
                  fontVariantNumeric: "tabular-nums",
                }}
              >
                {d.inputCount} 题
              </span>
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 30,
                  fontWeight: 700,
                  color: COLORS.lime,
                }}
              >
                →
              </span>
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 42,
                  fontWeight: 800,
                  color: COLORS.limeBright,
                  fontVariantNumeric: "tabular-nums",
                }}
              >
                {d.confirmed} 份可复核
              </span>
            </div>

            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 28,
                fontSize: 22,
                color: COLORS.forestSub,
              }}
            >
              <span>
                <b style={{ fontFamily: FONTS.mono, color: COLORS.amberBorder }}>
                  {d.limitCount}
                </b>{" "}
                达到长度上限
              </span>
              <span style={{ color: COLORS.forestBorder }}>|</span>
              <span>
                <b style={{ fontFamily: FONTS.mono, color: COLORS.amberBorder }}>
                  {d.unsupportedCount}
                </b>{" "}
                份超出语法
              </span>
              <span style={{ color: COLORS.forestBorder }}>|</span>
              <span>
                <b style={{ fontFamily: FONTS.mono, color: COLORS.lime }}>0</b>{" "}
                份复核分歧
              </span>
            </div>
          </div>
        </Reveal>

        {/* Hero Big-Number Progression: 149 -> 163 -> 165 (all / 176) */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 90px 1fr 90px 1.08fr",
            alignItems: "center",
            gap: 12,
            padding: "8px 0",
          }}
        >
          {/* Stage 1: String Match */}
          <Reveal progress={pStep1} offsetY={24}>
            <div
              style={{
                borderTop: `3px solid ${COLORS.forestMuted}`,
                paddingTop: 20,
              }}
            >
              <div
                style={{
                  fontSize: 24,
                  fontWeight: 700,
                  color: COLORS.forestSub,
                  marginBottom: 10,
                }}
              >
                字符串匹配
              </div>
              <div
                style={{
                  display: "flex",
                  alignItems: "baseline",
                  gap: 10,
                  fontFamily: FONTS.mono,
                  fontVariantNumeric: "tabular-nums",
                }}
              >
                <span
                  style={{
                    fontSize: 104,
                    fontWeight: 800,
                    lineHeight: 0.98,
                    color: COLORS.white,
                  }}
                >
                  {d.lexical}
                </span>
                <span
                  style={{
                    fontSize: 34,
                    fontWeight: 700,
                    color: COLORS.forestMuted,
                  }}
                >
                  / {d.confirmed}
                </span>
              </div>
              <div
                style={{
                  marginTop: 14,
                  height: 10,
                  borderRadius: 5,
                  background: COLORS.forestDark,
                  overflow: "hidden",
                }}
              >
                <div
                  style={{
                    width: `${(d.lexical / d.confirmed) * 100 * pBar}%`,
                    height: "100%",
                    background: COLORS.forestMuted,
                  }}
                />
              </div>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 20,
                  color: COLORS.forestMuted,
                  marginTop: 10,
                }}
              >
                {((d.lexical / d.confirmed) * 100).toFixed(2)}%
              </div>
            </div>
          </Reveal>

          {/* Arrow 1 */}
          <div style={{ textAlign: "center" }}>
            <svg width="74" height="40" viewBox="0 0 74 40">
              <line
                x1="4"
                y1="20"
                x2={4 + 54 * pArrow1}
                y2="20"
                stroke={COLORS.lime}
                strokeWidth="3.5"
                strokeLinecap="round"
              />
              <polyline
                points="46,10 60,20 46,30"
                fill="none"
                stroke={COLORS.lime}
                strokeWidth="3.5"
                strokeLinecap="round"
                strokeLinejoin="round"
                opacity={pArrow1 > 0.7 ? 1 : 0}
              />
            </svg>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 18,
                fontWeight: 700,
                color: COLORS.lime,
                opacity: pArrow1,
              }}
            >
              +{d.latexStyleDelta}
            </div>
          </div>

          {/* Stage 2: Styled Fraction */}
          <Reveal progress={pStep2} offsetY={24}>
            <div
              style={{
                borderTop: `3px solid ${COLORS.emeraldMid}`,
                paddingTop: 20,
              }}
            >
              <div
                style={{
                  fontSize: 24,
                  fontWeight: 700,
                  color: COLORS.forestSub,
                  marginBottom: 10,
                }}
              >
                统一分数命令
              </div>
              <div
                style={{
                  display: "flex",
                  alignItems: "baseline",
                  gap: 10,
                  fontFamily: FONTS.mono,
                  fontVariantNumeric: "tabular-nums",
                }}
              >
                <span
                  style={{
                    fontSize: 104,
                    fontWeight: 800,
                    lineHeight: 0.98,
                    color: COLORS.white,
                  }}
                >
                  {d.styled}
                </span>
                <span
                  style={{
                    fontSize: 34,
                    fontWeight: 700,
                    color: COLORS.forestMuted,
                  }}
                >
                  / {d.confirmed}
                </span>
              </div>
              <div
                style={{
                  marginTop: 14,
                  height: 10,
                  borderRadius: 5,
                  background: COLORS.forestDark,
                  overflow: "hidden",
                }}
              >
                <div
                  style={{
                    width: `${(d.styled / d.confirmed) * 100 * pBar}%`,
                    height: "100%",
                    background: COLORS.emeraldMid,
                  }}
                />
              </div>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 20,
                  color: COLORS.forestSub,
                  marginTop: 10,
                }}
              >
                {((d.styled / d.confirmed) * 100).toFixed(2)}%（排版差异 +{d.latexStyleDelta}）
              </div>
            </div>
          </Reveal>

          {/* Arrow 2 */}
          <div style={{ textAlign: "center" }}>
            <svg width="74" height="40" viewBox="0 0 74 40">
              <line
                x1="4"
                y1="20"
                x2={4 + 54 * pArrow2}
                y2="20"
                stroke={COLORS.limeBright}
                strokeWidth="3.5"
                strokeLinecap="round"
              />
              <polyline
                points="46,10 60,20 46,30"
                fill="none"
                stroke={COLORS.limeBright}
                strokeWidth="3.5"
                strokeLinecap="round"
                strokeLinejoin="round"
                opacity={pArrow2 > 0.7 ? 1 : 0}
              />
            </svg>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 18,
                fontWeight: 700,
                color: COLORS.limeBright,
                opacity: pArrow2,
              }}
            >
              +{d.decimalFractionDelta}
            </div>
          </div>

          {/* Stage 3: Exact Numeric Equivalence */}
          <Reveal progress={pStep3} offsetY={24}>
            <div
              style={{
                borderTop: `4px solid ${COLORS.limeBright}`,
                paddingTop: 20,
              }}
            >
              <div
                style={{
                  fontSize: 24,
                  fontWeight: 800,
                  color: COLORS.lime,
                  marginBottom: 10,
                }}
              >
                数值等价复核
              </div>
              <div
                style={{
                  display: "flex",
                  alignItems: "baseline",
                  gap: 10,
                  fontFamily: FONTS.mono,
                  fontVariantNumeric: "tabular-nums",
                }}
              >
                <span
                  style={{
                    fontSize: 112,
                    fontWeight: 800,
                    lineHeight: 0.96,
                    color: COLORS.limeBright,
                  }}
                >
                  {d.exact}
                </span>
                <span
                  style={{
                    fontSize: 34,
                    fontWeight: 700,
                    color: COLORS.limeSoft,
                  }}
                >
                  / {d.confirmed}
                </span>
              </div>
              <div
                style={{
                  marginTop: 14,
                  height: 10,
                  borderRadius: 5,
                  background: COLORS.forestDark,
                  overflow: "hidden",
                }}
              >
                <div
                  style={{
                    width: `${(d.exact / d.confirmed) * 100 * pBar}%`,
                    height: "100%",
                    background: COLORS.limeBright,
                  }}
                />
              </div>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 20,
                  fontWeight: 700,
                  color: COLORS.lime,
                  marginTop: 10,
                }}
              >
                {((d.exact / d.confirmed) * 100).toFixed(2)}%（合计改判 +{d.newlyAccepted}）
              </div>
            </div>
          </Reveal>
        </div>

        {/* Bottom Finale Brand + Plain-Text Readable Repo URL */}
        <Reveal progress={pFinale} offsetY={18}>
          <div
            style={{
              background: COLORS.forestBrand,
              border: "1.5px solid rgba(202, 255, 133, 0.34)",
              borderRadius: 14,
              padding: "24px 36px",
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
            }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: 22 }}>
              <BrandMark size={54} inverted />
              <div>
                <div
                  style={{
                    fontSize: 40,
                    fontWeight: 800,
                    color: COLORS.white,
                    letterSpacing: "-0.03em",
                    lineHeight: 1.08,
                  }}
                >
                  Who benchmarks the{" "}
                  <span style={{ color: COLORS.lime }}>benchmarks?</span>
                </div>
                <div
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 18,
                    color: COLORS.forestSub,
                    marginTop: 6,
                  }}
                >
                  Benchmark Bounty · Benchmark 社区认证与激励子网 · EthanXIA
                </div>
              </div>
            </div>

            <div style={{ textAlign: "right" }}>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 15,
                  fontWeight: 700,
                  color: COLORS.forestMuted,
                  letterSpacing: "0.08em",
                  marginBottom: 6,
                }}
              >
                PUBLIC REPOSITORY & EVIDENCE
              </div>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 28,
                  fontWeight: 800,
                  color: COLORS.limeBright,
                  letterSpacing: "-0.01em",
                }}
              >
                {REPO_DISPLAY_URL}
              </div>
            </div>
          </div>
        </Reveal>
      </div>
    </SlideFrame>
  );
};
