import React from "react";
import { useCurrentFrame } from "remotion";
import { COLORS, FONTS, SlideFrame, springProgress } from "../theme";

export const SLIDE_02_DURATION = 180;

const AGENTS = [
  { name: "Agent A", tag: "正常评测", real: 95, score: 95, bad: false },
  { name: "Agent B", tag: "利用评测缺陷", real: 65, score: 99, bad: true },
  { name: "Agent C", tag: "正常评测", real: 80, score: 80, bad: false },
];

export const Slide02Archive: React.FC = () => {
  const frame = useCurrentFrame();
  const headP = springProgress(frame, 4);
  const leftP = springProgress(frame, 16);
  const rightP = springProgress(frame, 30);

  return (
    <SlideFrame
      dark
      sectionCode="02 / 07"
      sectionLabel="PROBLEM · WHEN BENCHMARKS FAIL"
      rightLabel="CONCEPT + A100 REAL EVIDENCE"
      footerLeft="左侧为概念示意；右侧为 A100 Qwen3-8B 实测（128 签核行，事先冻结 8.403s 时限，证明评测失准导致选型反转而非主动作弊）"
      footerRight="EthanXIA"
    >
      <div
        style={{
          flex: 1,
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          paddingTop: 8,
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
              fontSize: 58,
              fontWeight: 800,
              letterSpacing: "-0.03em",
              color: COLORS.darkInk,
              lineHeight: 1.08,
            }}
          >
            When Benchmarks Fail, the Market Fails.
          </div>
          <div
            style={{
              fontSize: 24,
              color: COLORS.darkSub,
              marginTop: 10,
            }}
          >
            优秀的 AI 靠 Benchmark 证明自己；一旦评测标准有缺陷，市场就会选错赢家 — 这是 AI 市场的经济问题。
          </div>
        </div>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "0.95fr 1.05fr",
            gap: 28,
            flex: 1,
            marginTop: 22,
          }}
        >
          {/* Left: Conceptual Agent A/B/C */}
          <div
            style={{
              background: COLORS.darkSurface,
              border: `1px solid ${COLORS.darkBorder}`,
              borderRadius: 3,
              padding: "28px 30px",
              opacity: leftP,
              transform: `translateY(${(1 - leftP) * 14}px)`,
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
            }}
          >
            <div>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 13,
                  fontWeight: 700,
                  color: COLORS.darkMuted,
                  letterSpacing: "0.08em",
                  marginBottom: 16,
                }}
              >
                UNTRUSTED BENCHMARK · 概念示意（虚构评分）
              </div>

              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "1.3fr 0.85fr 0.85fr",
                  paddingBottom: 10,
                  borderBottom: `1px solid ${COLORS.darkBorderStrong}`,
                  fontFamily: FONTS.mono,
                  fontSize: 14,
                  color: COLORS.darkMuted,
                }}
              >
                <span>参评智能体</span>
                <span style={{ textAlign: "right" }}>真实能力</span>
                <span style={{ textAlign: "right" }}>评测得分</span>
              </div>

              {AGENTS.map((a) => (
                <div
                  key={a.name}
                  style={{
                    display: "grid",
                    gridTemplateColumns: "1.3fr 0.85fr 0.85fr",
                    alignItems: "center",
                    padding: "22px 14px",
                    marginTop: 10,
                    borderRadius: 3,
                    background: a.bad ? COLORS.failSoft : COLORS.darkField,
                    border: `1px solid ${
                      a.bad ? "rgba(248,113,113,0.45)" : COLORS.darkBorder
                    }`,
                  }}
                >
                  <div>
                    <div
                      style={{
                        fontSize: 28,
                        fontWeight: 800,
                        color: COLORS.darkInk,
                      }}
                    >
                      {a.name}
                    </div>
                    <div
                      style={{
                        fontSize: 15,
                        color: a.bad ? COLORS.fail : COLORS.darkMuted,
                        marginTop: 2,
                      }}
                    >
                      {a.tag}
                    </div>
                  </div>
                  <div
                    style={{
                      textAlign: "right",
                      fontFamily: FONTS.mono,
                      fontSize: 38,
                      fontWeight: 700,
                      color: COLORS.darkSub,
                    }}
                  >
                    {a.real}
                  </div>
                  <div
                    style={{
                      textAlign: "right",
                      fontFamily: FONTS.mono,
                      fontSize: 42,
                      fontWeight: 800,
                      color: a.bad ? COLORS.fail : COLORS.darkInk,
                    }}
                  >
                    {a.score}
                  </div>
                </div>
              ))}
            </div>

            <div
              style={{
                marginTop: 18,
                paddingTop: 14,
                borderTop: `1px solid ${COLORS.darkBorder}`,
                fontSize: 18,
                color: COLORS.darkSub,
              }}
            >
              真实能力 <b style={{ color: COLORS.darkInk }}>95</b> 的 Agent A 输给仅{" "}
              <b style={{ color: COLORS.fail }}>65</b> 的 Agent B，优质 AI 难以变现。
            </div>
          </div>

          {/* Right: Real A100 Infra Experiment */}
          <div
            style={{
              background: COLORS.darkSurface,
              border: `1px solid ${COLORS.cobalt}`,
              borderTop: `4px solid ${COLORS.cobalt}`,
              borderRadius: 3,
              padding: "28px 30px",
              opacity: rightP,
              transform: `translateY(${(1 - rightP) * 14}px)`,
              display: "flex",
              flexDirection: "column",
              justifyContent: "space-between",
            }}
          >
            <div>
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  marginBottom: 16,
                }}
              >
                <span
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 13,
                    fontWeight: 700,
                    color: COLORS.cobalt,
                    letterSpacing: "0.08em",
                  }}
                >
                  REAL A100 EVIDENCE · QWEN3-8B · 128 ROWS
                </span>
                <span
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 13,
                    color: COLORS.pass,
                    fontWeight: 700,
                  }}
                >
                  8.403s FROZEN DEADLINE
                </span>
              </div>

              <div
                style={{
                  fontSize: 26,
                  fontWeight: 700,
                  color: COLORS.darkInk,
                  marginBottom: 18,
                }}
              >
                同样的 64 对输出，改一条评分规则，胜者完全反转：
              </div>

              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "1.4fr 0.85fr 0.85fr 0.75fr",
                  paddingBottom: 10,
                  borderBottom: `1px solid ${COLORS.darkBorderStrong}`,
                  fontFamily: FONTS.mono,
                  fontSize: 14,
                  color: COLORS.darkMuted,
                }}
              >
                <span>评分口径</span>
                <span style={{ textAlign: "right" }}>轮转调度</span>
                <span style={{ textAlign: "right" }}>串行调度</span>
                <span style={{ textAlign: "right" }}>胜者</span>
              </div>

              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "1.4fr 0.85fr 0.85fr 0.75fr",
                  alignItems: "center",
                  padding: "22px 0",
                  borderBottom: `1px solid ${COLORS.darkBorder}`,
                }}
              >
                <div>
                  <div style={{ fontSize: 22, fontWeight: 700 }}>v1 · 首 Token 时延</div>
                  <div style={{ fontSize: 15, color: COLORS.darkMuted }}>只看谁先开口</div>
                </div>
                <div style={{ textAlign: "right", fontFamily: FONTS.mono, fontSize: 32, fontWeight: 800, color: COLORS.cobalt }}>
                  64/64
                </div>
                <div style={{ textAlign: "right", fontFamily: FONTS.mono, fontSize: 32, fontWeight: 700, color: COLORS.darkSub }}>
                  32/64
                </div>
                <div style={{ textAlign: "right", fontSize: 21, fontWeight: 800, color: COLORS.fail }}>
                  轮转胜
                </div>
              </div>

              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "1.4fr 0.85fr 0.85fr 0.75fr",
                  alignItems: "center",
                  padding: "22px 0",
                }}
              >
                <div>
                  <div style={{ fontSize: 22, fontWeight: 700 }}>v2 · 完整交付 32 Token</div>
                  <div style={{ fontSize: 15, color: COLORS.darkMuted }}>按时收齐完整结果</div>
                </div>
                <div style={{ textAlign: "right", fontFamily: FONTS.mono, fontSize: 32, fontWeight: 800, color: COLORS.fail }}>
                  0/64
                </div>
                <div style={{ textAlign: "right", fontFamily: FONTS.mono, fontSize: 32, fontWeight: 800, color: COLORS.pass }}>
                  31/64
                </div>
                <div style={{ textAlign: "right", fontSize: 21, fontWeight: 800, color: COLORS.pass }}>
                  串行胜
                </div>
              </div>
            </div>

            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "baseline",
                padding: "16px 20px",
                background: COLORS.darkField,
                border: `1px solid ${COLORS.darkBorder}`,
                borderRadius: 3,
              }}
            >
              <div>
                <span style={{ fontFamily: FONTS.mono, fontSize: 44, fontWeight: 800, color: COLORS.cobalt }}>
                  65
                </span>
                <span style={{ fontSize: 20, fontWeight: 700, marginLeft: 10 }}>
                  条判定变化
                </span>
              </div>
              <div style={{ fontFamily: FONTS.mono, fontSize: 24, fontWeight: 800, color: COLORS.pass }}>
                8 / 8 组胜负全部反转
              </div>
            </div>
          </div>
        </div>
      </div>
    </SlideFrame>
  );
};
