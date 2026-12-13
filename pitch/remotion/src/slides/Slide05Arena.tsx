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
import { ARENA_EXPERIMENT, DEMO_URL } from "../data";

export const SLIDE_05_DURATION = 74;

export const Slide05Arena: React.FC = () => {
  const frame = useCurrentFrame();

  const pTitle = springProgress(frame, 1);
  const pBars = easeOutCubic(frame, 10, 44);
  const pRight = springProgress(frame, 20);
  const pCaveat = springProgress(frame, 36);

  const maxQ = 6.5;
  const baselineX = (5.905 / maxQ) * 100;

  return (
    <SlideFrame
      dark
      sectionCode="05 / STRATEGY ARENA & BENCHMARK"
      sectionLabel="1,000 PERMUTATIONS · K=12 CANDIDATES · LIVE 2-MINER BATTLE"
      rightLabel="competition.py · archive.json"
      footerLeft="本对照仅比较固定提交名额下的候选筛选，不能证明去中心化优于全量核对。"
      footerRight="按 D 现场对战 · 127.0.0.1:8519"
    >
      <div style={{ display: "flex", flexDirection: "column", height: "100%" }}>
        {/* Header */}
        <Reveal progress={pTitle} offsetY={20}>
          <div style={{ marginBottom: 30 }}>
            <h2
              style={{
                margin: 0,
                fontSize: 50,
                fontWeight: 800,
                letterSpacing: "-0.035em",
                lineHeight: 1.14,
                color: COLORS.white,
              }}
            >
              同样提交 12 条，
              <span style={{ color: COLORS.lime }}>轮转覆盖更多题</span>，
              排版命中更多条
            </h2>
          </div>
        </Reveal>

        {/* Main 2-Column Split */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1.24fr 0.76fr",
            gap: 56,
            flex: 1,
            alignItems: "stretch",
          }}
        >
          {/* Left: Precision Benchmark Chart */}
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
              borderRight: `1px solid ${COLORS.forestBorder}`,
              paddingRight: 48,
            }}
          >
            <div>
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "baseline",
                  marginBottom: 22,
                }}
              >
                <span
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 17,
                    fontWeight: 700,
                    color: COLORS.lime,
                    letterSpacing: "0.06em",
                  }}
                >
                  POOL = 1,297 FAILED · BUDGET = 12
                </span>
                <span
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 16,
                    color: COLORS.forestMuted,
                  }}
                >
                  1,000 种排列均值（共 9 题存在差异）
                </span>
              </div>

              {/* Column Headers */}
              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "235px 1fr 120px 108px",
                  gap: 18,
                  paddingBottom: 12,
                  borderBottom: `1px solid ${COLORS.forestBorder}`,
                  fontFamily: FONTS.mono,
                  fontSize: 16,
                  color: COLORS.forestMuted,
                }}
              >
                <span>策略</span>
                <span>平均覆盖题数（/ 9 题）</span>
                <span style={{ textAlign: "right" }}>确认条数</span>
                <span style={{ textAlign: "right" }}>覆盖写法</span>
              </div>

              {/* Strategy Rows */}
              <div style={{ position: "relative" }}>
                {ARENA_EXPERIMENT.strategies.map((st, idx) => {
                  const rowDelay = easeOutCubic(frame, 10 + idx * 6, 42 + idx * 6);
                  const barPct = (st.questions / maxQ) * 100 * rowDelay;

                  return (
                    <div
                      key={st.id}
                      style={{
                        display: "grid",
                        gridTemplateColumns: "235px 1fr 120px 108px",
                        gap: 18,
                        alignItems: "center",
                        padding: "22px 0",
                        borderBottom: "1px solid rgba(35, 92, 75, 0.6)",
                        borderTop: st.isBaseline
                          ? `1.5px dashed ${COLORS.forestMuted}`
                          : "none",
                        marginTop: st.isBaseline ? 8 : 0,
                      }}
                    >
                      {/* Label */}
                      <div>
                        <div
                          style={{
                            fontSize: 25,
                            fontWeight: 800,
                            color: st.highlight
                              ? COLORS.limeBright
                              : st.isBaseline
                              ? COLORS.forestSub
                              : COLORS.white,
                          }}
                        >
                          {st.name}
                        </div>
                        <div
                          style={{
                            fontFamily: FONTS.mono,
                            fontSize: 16,
                            color: st.isBaseline
                              ? COLORS.amberBorder
                              : COLORS.forestMuted,
                            marginTop: 4,
                          }}
                        >
                          {st.tag}
                        </div>
                      </div>

                      {/* Animated Bar + Question Value */}
                      <div style={{ position: "relative" }}>
                        <div
                          style={{
                            position: "relative",
                            height: 36,
                            background: COLORS.forestDark,
                            borderRadius: 6,
                            overflow: "hidden",
                            border: st.isBaseline
                              ? `1px dashed ${COLORS.forestMuted}`
                              : `1px solid ${COLORS.forestBorder}`,
                          }}
                        >
                          {!st.isBaseline && (
                            <div
                              style={{
                                position: "absolute",
                                left: `${baselineX}%`,
                                top: 0,
                                bottom: 0,
                                width: 1.5,
                                borderLeft: `1.5px dashed rgba(232, 196, 142, ${0.45 * pBars})`,
                                zIndex: 2,
                              }}
                            />
                          )}
                          <div
                            style={{
                              width: `${barPct}%`,
                              height: "100%",
                              background: st.highlight
                                ? COLORS.lime
                                : st.isBaseline
                                ? "rgba(127, 165, 150, 0.55)"
                                : st.id === "latex_style"
                                ? COLORS.emeraldMid
                                : COLORS.terracotta,
                              borderRadius: 4,
                            }}
                          />
                        </div>
                        <div
                          style={{
                            display: "flex",
                            justifyContent: "space-between",
                            marginTop: 7,
                            fontFamily: FONTS.mono,
                            fontSize: 19,
                          }}
                        >
                          <span
                            style={{
                              fontWeight: 800,
                              color: st.highlight
                                ? COLORS.limeBright
                                : COLORS.white,
                              fontVariantNumeric: "tabular-nums",
                            }}
                          >
                            {st.questionsDisplay} 题
                          </span>
                          {st.highlight && (
                            <span style={{ color: COLORS.lime, fontSize: 16 }}>
                              轮转 5.85 vs 仅排版 3.55
                            </span>
                          )}
                          {st.id === "latex_style" && (
                            <span style={{ color: COLORS.forestMuted, fontSize: 16 }}>
                              12 条全命中，局限于 1 类写法
                            </span>
                          )}
                          {st.isBaseline && (
                            <span style={{ color: COLORS.amberBorder, fontSize: 16 }}>
                              预先核对全部 1,297 条
                            </span>
                          )}
                        </div>
                      </div>

                      {/* Confirmed Rows */}
                      <div
                        style={{
                          textAlign: "right",
                          fontFamily: FONTS.mono,
                          fontSize: 28,
                          fontWeight: 800,
                          color: st.highlight
                            ? COLORS.lime
                            : st.id === "random"
                            ? COLORS.terracottaGlow
                            : COLORS.white,
                          fontVariantNumeric: "tabular-nums",
                        }}
                      >
                        {st.rows % 1 === 0 ? st.rows.toFixed(0) : st.rowsDisplay}
                      </div>

                      {/* Forms Covered */}
                      <div
                        style={{
                          textAlign: "right",
                          fontFamily: FONTS.mono,
                          fontSize: 24,
                          fontWeight: 700,
                          color: st.highlight
                            ? COLORS.limeBright
                            : COLORS.forestSub,
                        }}
                      >
                        {st.formsLabel}
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>

            <div
              style={{
                fontSize: 18,
                color: COLORS.forestMuted,
                lineHeight: 1.5,
              }}
            >
              轮转覆盖全部 3 类写法（平均 5.85 题、11.16 条），仅排版集中命中 12 条但只看 1 类写法（3.55 题）。
            </div>
          </div>

          {/* Right: Live 2-Miner Battle + Explicit Methodological Boundary */}
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
              gap: 24,
            }}
          >
            {/* Live Battle Section */}
            <Reveal progress={pRight} offsetY={22}>
              <div
                style={{
                  background: COLORS.forestDark,
                  border: `1.5px solid ${COLORS.forestBorder}`,
                  borderRadius: 14,
                  padding: "30px 32px",
                }}
              >
                <div
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 16,
                    fontWeight: 800,
                    color: COLORS.lime,
                    letterSpacing: "0.08em",
                    marginBottom: 12,
                  }}
                >
                  LIVE ARENA · 现场双矿工策略对战
                </div>
                <div
                  style={{
                    fontSize: 28,
                    fontWeight: 800,
                    color: COLORS.white,
                    lineHeight: 1.28,
                    marginBottom: 18,
                  }}
                >
                  Nova vs Atlas：各挑 3 条，同账本结算
                </div>
                <div
                  style={{
                    display: "flex",
                    flexDirection: "column",
                    gap: 14,
                    fontSize: 21,
                    color: COLORS.forestSub,
                    lineHeight: 1.48,
                  }}
                >
                  <div>· 现场为两名模拟矿工任选策略与种子（0–999）</div>
                  <div>
                    · 从 1,297 条未通过记录中各选{" "}
                    <b style={{ color: COLORS.lime }}>3 条</b> 轮流签名提交
                  </div>
                  <div>
                    · 首个有效根因拿 <b style={{ color: COLORS.white }}>70</b>{" "}
                    积分，同根因后续命中归零
                  </div>
                </div>
                <div
                  style={{
                    marginTop: 22,
                    paddingTop: 16,
                    borderTop: `1px solid ${COLORS.forestBorder}`,
                    display: "flex",
                    justifyContent: "space-between",
                    alignItems: "center",
                    fontFamily: FONTS.mono,
                    fontSize: 17,
                  }}
                >
                  <span style={{ color: COLORS.lime }}>按 D 打开现场对战</span>
                  <span style={{ color: COLORS.forestMuted }}>{DEMO_URL}</span>
                </div>
              </div>
            </Reveal>

            {/* Honest Scientific Boundary Callout */}
            <Reveal progress={pCaveat} offsetY={22}>
              <div
                style={{
                  borderLeft: `4px solid ${COLORS.amberBorder}`,
                  background: "rgba(232, 196, 142, 0.08)",
                  padding: "24px 26px",
                  borderRadius: "0 12px 12px 0",
                }}
              >
                <div
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 16,
                    fontWeight: 800,
                    color: COLORS.amberBorder,
                    letterSpacing: "0.08em",
                    marginBottom: 10,
                  }}
                >
                  SCOPE BOUNDARY · 对照口径
                </div>
                <div
                  style={{
                    fontSize: 23,
                    fontWeight: 800,
                    color: COLORS.white,
                    lineHeight: 1.38,
                    marginBottom: 10,
                  }}
                >
                  提交名额相同，本地筛选成本不同
                </div>
                <div
                  style={{
                    fontSize: 20,
                    lineHeight: 1.52,
                    color: COLORS.forestSub,
                  }}
                >
                  集中式全扫（5.91 题、12 条）预先核对全部 1,297 条候选。本实验只衡量固定名额下的策略覆盖，不能证明去中心化优于全扫。完整认证仍须全量复核。
                </div>
              </div>
            </Reveal>
          </div>
        </div>
      </div>
    </SlideFrame>
  );
};
