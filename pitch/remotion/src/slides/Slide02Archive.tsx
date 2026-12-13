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
import { VSR_ARCHIVE } from "../data";

export const SLIDE_02_DURATION = 74;

export const Slide02Archive: React.FC = () => {
  const frame = useCurrentFrame();

  const pTitle = springProgress(frame, 1);
  const pFunnel1 = easeOutCubic(frame, 8, 26);
  const pFunnel2 = easeOutCubic(frame, 14, 34);
  const pFunnel3 = easeOutCubic(frame, 20, 42);
  const pScore = springProgress(frame, 18);
  const pGauge = easeOutCubic(frame, 24, 52);
  const pSeg = easeOutCubic(frame, 34, 58);
  const pBottom = springProgress(frame, 46);

  const animatedPct = (
    VSR_ARCHIVE.lexicalPct +
    (VSR_ARCHIVE.exactPct - VSR_ARCHIVE.lexicalPct) * pGauge
  ).toFixed(2);

  const segColors = [COLORS.forestBrand, COLORS.emeraldMid, COLORS.limeDark];

  return (
    <SlideFrame
      dark={false}
      sectionCode="02 / REAL ARCHIVE AUDIT"
      sectionLabel="VSR PUBLIC ARCHIVE · QWEN2.5-7B-INSTRUCT ON MATH-500"
      rightLabel="evidence/vsr/archive.json"
      footerLeft="VSR 原档案定位为字符串初筛，本次仅复核限定语法内的最终答案，不改官方榜单，不做作弊指控。"
      footerRight="derivations.json · 5,709 / 5,709 一致"
    >
      <div style={{ display: "flex", flexDirection: "column", height: "100%" }}>
        {/* Headline */}
        <Reveal progress={pTitle} offsetY={20}>
          <div style={{ marginBottom: 30 }}>
            <h2
              style={{
                margin: 0,
                fontSize: 58,
                fontWeight: 800,
                letterSpacing: "-0.035em",
                lineHeight: 1.12,
                color: COLORS.paperInk,
              }}
            >
              5,709 份数值回答，
              <span style={{ color: COLORS.emerald }}>84 条判定改变</span>
            </h2>
          </div>
        </Reveal>

        {/* Main 2-Zone Editorial Grid */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "0.92fr 1.08fr",
            gap: 64,
            flex: 1,
            alignItems: "stretch",
          }}
        >
          {/* Left Zone: Scope Narrowing Funnel */}
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
              borderRight: `1px solid ${COLORS.paperBorder}`,
              paddingRight: 52,
            }}
          >
            <div>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 18,
                  fontWeight: 700,
                  color: COLORS.paperMuted,
                  letterSpacing: "0.08em",
                  marginBottom: 22,
                }}
              >
                AUDIT SCOPE FUNNEL · 复核范围收敛
              </div>

              {/* Tier 1 */}
              <div style={{ marginBottom: 26 }}>
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "baseline",
                    marginBottom: 8,
                  }}
                >
                  <span style={{ fontSize: 24, fontWeight: 700, color: COLORS.paperInk }}>
                    公开归档总回答
                  </span>
                  <span
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: 48,
                      fontWeight: 800,
                      color: COLORS.paperInk,
                      fontVariantNumeric: "tabular-nums",
                    }}
                  >
                    8,000
                  </span>
                </div>
                <div
                  style={{
                    height: 16,
                    background: COLORS.paperLine,
                    borderRadius: 4,
                    overflow: "hidden",
                  }}
                >
                  <div
                    style={{
                      width: `${100 * pFunnel1}%`,
                      height: "100%",
                      background: COLORS.forestMuted,
                    }}
                  />
                </div>
                <div style={{ fontSize: 19, color: COLORS.paperSub, marginTop: 8 }}>
                  MATH-500 共 500 题 × 每题 16 次采样全部对齐
                </div>
              </div>

              {/* Tier 2 */}
              <div style={{ marginBottom: 26 }}>
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "baseline",
                    marginBottom: 8,
                  }}
                >
                  <span style={{ fontSize: 24, fontWeight: 700, color: COLORS.emerald }}>
                    精确数值可复核范围
                  </span>
                  <span
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: 48,
                      fontWeight: 800,
                      color: COLORS.emerald,
                      fontVariantNumeric: "tabular-nums",
                    }}
                  >
                    5,709
                  </span>
                </div>
                <div
                  style={{
                    height: 16,
                    background: COLORS.paperLine,
                    borderRadius: 4,
                    overflow: "hidden",
                  }}
                >
                  <div
                    style={{
                      width: `${(5709 / 8000) * 100 * pFunnel2}%`,
                      height: "100%",
                      background: COLORS.forestBrand,
                    }}
                  />
                </div>
                <div style={{ fontSize: 19, color: COLORS.paperSub, marginTop: 8 }}>
                  覆盖 <b>367 道题</b>（另 2,128 参考值 + 163 模型输出超语法排除）
                </div>
              </div>

              {/* Tier 3 */}
              <div>
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "baseline",
                    marginBottom: 8,
                  }}
                >
                  <span style={{ fontSize: 24, fontWeight: 700, color: COLORS.terracottaDeep }}>
                    确认等值误拒差异
                  </span>
                  <span
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: 48,
                      fontWeight: 800,
                      color: COLORS.terracotta,
                      fontVariantNumeric: "tabular-nums",
                    }}
                  >
                    84
                  </span>
                </div>
                <div
                  style={{
                    height: 16,
                    background: COLORS.paperLine,
                    borderRadius: 4,
                    overflow: "hidden",
                  }}
                >
                  <div
                    style={{
                      width: `${Math.max(5.5, (84 / 8000) * 100 * 6) * pFunnel3}%`,
                      height: "100%",
                      background: COLORS.terracotta,
                    }}
                  />
                </div>
                <div style={{ fontSize: 19, color: COLORS.paperSub, marginTop: 8 }}>
                  涉及 <b>9 道题</b> · 归并 <b>1 个可付费根因</b> · 误放为 <b>0</b>
                </div>
              </div>
            </div>

            {/* Independent Formula Cross-check Callout */}
            <Reveal progress={pBottom} offsetY={16}>
              <div
                style={{
                  borderLeft: `4px solid ${COLORS.emerald}`,
                  background: COLORS.paperTagBg,
                  padding: "16px 20px",
                  borderRadius: "0 10px 10px 0",
                }}
              >
                <div
                  style={{
                    fontSize: 20,
                    fontWeight: 700,
                    color: COLORS.paperTagInk,
                    marginBottom: 4,
                  }}
                >
                  两路复核一致，9 道题公式重算吻合
                </div>
                <div style={{ fontSize: 19, color: COLORS.paperInk, lineHeight: 1.48 }}>
                  整数交叉相乘与{" "}
                  <span style={{ fontFamily: FONTS.mono }}>Math-Verify 0.9.0</span>{" "}
                  在 5,709 条上完全一致。9 道受影响题已另按数学公式手工重算吻合（
                  <span style={{ fontFamily: FONTS.mono }}>derivations.json</span>
                  ）。
                </div>
              </div>
            </Reveal>
          </div>

          {/* Right Zone: Score Shift + 84-Row Form Breakdown */}
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
            }}
          >
            {/* Score Shift Hero Metric */}
            <Reveal progress={pScore} offsetY={20}>
              <div
                style={{
                  borderBottom: `1px solid ${COLORS.paperBorder}`,
                  paddingBottom: 26,
                }}
              >
                <div
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 18,
                    fontWeight: 700,
                    color: COLORS.paperMuted,
                    letterSpacing: "0.08em",
                    marginBottom: 14,
                  }}
                >
                  IN-SCOPE PASS RATE SHIFT · 同批回答给分率
                </div>

                <div
                  style={{
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    gap: 20,
                  }}
                >
                  <div>
                    <div style={{ fontSize: 19, color: COLORS.paperSub, fontWeight: 600 }}>
                      字符串初筛
                    </div>
                    <div
                      style={{
                        fontFamily: FONTS.mono,
                        fontSize: 58,
                        fontWeight: 800,
                        color: COLORS.paperMuted,
                        fontVariantNumeric: "tabular-nums",
                        lineHeight: 1.05,
                      }}
                    >
                      77.28%
                    </div>
                    <div
                      style={{
                        fontFamily: FONTS.mono,
                        fontSize: 19,
                        color: COLORS.paperMuted,
                        marginTop: 4,
                      }}
                    >
                      4,412 / 5,709
                    </div>
                  </div>

                  <div
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: 36,
                      fontWeight: 700,
                      color: COLORS.emerald,
                    }}
                  >
                    →
                  </div>

                  <div>
                    <div style={{ fontSize: 19, color: COLORS.emerald, fontWeight: 700 }}>
                      精确数值复核
                    </div>
                    <div
                      style={{
                        fontFamily: FONTS.mono,
                        fontSize: 66,
                        fontWeight: 800,
                        color: COLORS.forestBrand,
                        fontVariantNumeric: "tabular-nums",
                        lineHeight: 1.05,
                      }}
                    >
                      {animatedPct}%
                    </div>
                    <div
                      style={{
                        fontFamily: FONTS.mono,
                        fontSize: 19,
                        color: COLORS.emerald,
                        fontWeight: 700,
                        marginTop: 4,
                      }}
                    >
                      4,496 / 5,709（+1.47 pp）
                    </div>
                  </div>
                </div>

                {/* Precision Bar */}
                <div style={{ marginTop: 18 }}>
                  <div
                    style={{
                      position: "relative",
                      height: 18,
                      background: COLORS.paperLine,
                      borderRadius: 6,
                      overflow: "hidden",
                    }}
                  >
                    <div
                      style={{
                        position: "absolute",
                        left: 0,
                        top: 0,
                        bottom: 0,
                        width: "77.28%",
                        background: "#9eb8ab",
                      }}
                    />
                    <div
                      style={{
                        position: "absolute",
                        left: "77.28%",
                        top: 0,
                        bottom: 0,
                        width: `${1.47 * 4.5 * pGauge}%`,
                        background: COLORS.emerald,
                      }}
                    />
                  </div>
                </div>
              </div>
            </Reveal>

            {/* 84-Diff Breakdown */}
            <div style={{ paddingTop: 22 }}>
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "baseline",
                  marginBottom: 14,
                }}
              >
                <span
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 18,
                    fontWeight: 700,
                    color: COLORS.paperMuted,
                    letterSpacing: "0.08em",
                  }}
                >
                  84 条差异的三类写法（同属 1 个数值等价根因）
                </span>
                <span
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 18,
                    fontWeight: 700,
                    color: COLORS.paperInk,
                  }}
                >
                  50 + 23 + 11 = 84
                </span>
              </div>

              {/* Segmented Stacked Bar */}
              <div
                style={{
                  display: "flex",
                  height: 28,
                  borderRadius: 7,
                  overflow: "hidden",
                  gap: 3,
                  marginBottom: 20,
                }}
              >
                {VSR_ARCHIVE.forms.map((f, idx) => (
                  <div
                    key={f.key}
                    style={{
                      width: `${(f.count / 84) * 100 * pSeg}%`,
                      background: segColors[idx],
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                      color: COLORS.white,
                      fontFamily: FONTS.mono,
                      fontSize: 16,
                      fontWeight: 700,
                    }}
                  >
                    {pSeg > 0.65 ? `${f.count}` : ""}
                  </div>
                ))}
              </div>

              {/* Crisp Hairline Rows */}
              <div style={{ display: "flex", flexDirection: "column" }}>
                {VSR_ARCHIVE.forms.map((f, idx) => (
                  <div
                    key={f.key}
                    style={{
                      display: "grid",
                      gridTemplateColumns: "90px 210px 1fr",
                      alignItems: "center",
                      padding: "15px 0",
                      borderTop: `1px solid ${COLORS.paperBorder}`,
                      opacity: easeOutCubic(frame, 34 + idx * 5, 50 + idx * 5),
                    }}
                  >
                    <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                      <span
                        style={{
                          width: 12,
                          height: 12,
                          borderRadius: 3,
                          background: segColors[idx],
                          flexShrink: 0,
                        }}
                      />
                      <span
                        style={{
                          fontFamily: FONTS.mono,
                          fontSize: 32,
                          fontWeight: 800,
                          color: COLORS.paperInk,
                          fontVariantNumeric: "tabular-nums",
                        }}
                      >
                        {f.count}
                      </span>
                    </div>
                    <div style={{ fontSize: 22, fontWeight: 700, color: COLORS.paperInk }}>
                      {f.label}
                    </div>
                    <div
                      style={{
                        textAlign: "right",
                        fontFamily: FONTS.mono,
                        fontSize: 19,
                        color: COLORS.paperSub,
                      }}
                    >
                      <span style={{ color: COLORS.paperInk, fontWeight: 700 }}>
                        {f.exampleLeft}
                      </span>{" "}
                      ≠{" "}
                      <span style={{ color: COLORS.emerald, fontWeight: 700 }}>
                        {f.exampleRight}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      </div>
    </SlideFrame>
  );
};
