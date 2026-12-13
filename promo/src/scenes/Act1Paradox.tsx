import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import {
  COLORS,
  FONTS,
  GridBackdrop,
  MaskedReveal,
  SPRING_CRISP,
  SPRING_SNAPPY,
  TopTelemetryBar,
  easeInOutQuart,
  easeOutCubic,
  springProgress,
} from "../design";

const SAMPLES = Array.from({ length: 16 }, (_, i) => `M266.${String(i).padStart(2, "0")}`);

export const Act1Paradox: React.FC = () => {
  const frame = useCurrentFrame();

  // Entrance animations
  const topReveal = easeOutCubic(frame, 0, 14);
  const problemReveal = springProgress(frame, 6, SPRING_CRISP);
  const leftCardP = springProgress(frame, 14, SPRING_CRISP);
  const rightCardP = springProgress(frame, 22, SPRING_CRISP);

  // Beat 45: Highlight the single letter 'd'
  const dHighlight = springProgress(frame, 45, SPRING_SNAPPY);

  // Beat 70: "16 次回答全部写对"
  const stmtP = springProgress(frame, 68, SPRING_CRISP);
  // Beat 90: "原判 0 / 16" slam
  const zeroSlam = springProgress(frame, 88, SPRING_SNAPPY);
  // Beat 135: Wave flip to 16 / 16
  const flipMaster = springProgress(frame, 135, SPRING_CRISP);
  const scanProgress = easeInOutQuart(frame, 132, 178);

  // Animated flipped counter 0 -> 16
  const verifiedCount = Math.round(
    interpolate(frame, [135, 172], [0, 16], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
    })
  );

  // Footnote entrance
  const footReveal = easeOutCubic(frame, 178, 198);

  // Clean architectural exit curtain (frames 224-240)
  const exitP = easeInOutQuart(frame, 224, 240);

  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(160deg, ${COLORS.forestDeep} 0%, ${COLORS.forestDark} 100%)`,
        fontFamily: FONTS.sans,
        color: COLORS.white,
        overflow: "hidden",
      }}
    >
      <GridBackdrop dark frame={frame} />

      <TopTelemetryBar
        dark
        sectionCode="01"
        sectionLabel="MATH-500 · 题 #266 · test/prealgebra/1742.json"
        rightLabel="Qwen2.5-7B-Instruct · VSR 公开记录"
        opacity={topReveal * (1 - exitP)}
      />

      <div
        style={{
          position: "absolute",
          top: 112,
          left: 88,
          right: 88,
          bottom: 52,
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          transform: `translate3d(0, ${-exitP * 48}px, 0)`,
          opacity: 1 - exitP,
        }}
      >
        {/* Problem Context Line */}
        <div
          style={{
            display: "flex",
            alignItems: "center",
            justifyContent: "space-between",
            opacity: problemReveal,
            transform: `translate3d(0, ${(1 - problemReveal) * 20}px, 0)`,
          }}
        >
          <div
            style={{
              fontSize: 34,
              fontWeight: 600,
              color: COLORS.forestSub,
              letterSpacing: "-0.01em",
            }}
          >
            从 1–100 等概率选一个整数，选中 3 的倍数的概率是多少？
          </div>
          <div
            style={{
              fontFamily: FONTS.mono,
              fontSize: 24,
              fontWeight: 700,
              color: COLORS.lime,
              background: "rgba(202, 255, 133, 0.12)",
              border: "1px solid rgba(202, 255, 133, 0.35)",
              padding: "8px 20px",
              borderRadius: 10,
              flexShrink: 0,
            }}
          >
            正确答案 = 33/100
          </div>
        </div>

        {/* Hero Side-by-Side LaTeX Diff */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr",
            gap: 32,
            marginTop: 18,
            position: "relative",
          }}
        >
          {/* Model Output */}
          <div
            style={{
              background: "rgba(19, 66, 54, 0.58)",
              border: `1.5px solid rgba(202, 255, 133, 0.22)`,
              borderRadius: 24,
              padding: "30px 40px 36px",
              transform: `translate3d(0, ${(1 - leftCardP) * 32}px, 0) scale(${0.96 + leftCardP * 0.04})`,
              opacity: leftCardP,
            }}
          >
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 22,
                fontWeight: 700,
                color: COLORS.forestMuted,
                letterSpacing: "0.08em",
                marginBottom: 18,
                display: "flex",
                justifyContent: "space-between",
              }}
            >
              <span>模型原答 · 16 次采样</span>
              <span style={{ color: COLORS.lime }}>VALUE = 33/100</span>
            </div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 66,
                fontWeight: 700,
                letterSpacing: "-0.03em",
                color: COLORS.white,
                lineHeight: 1.15,
              }}
            >
              \frac&#123;33&#125;&#123;100&#125;
            </div>
          </div>

          {/* Reference Output with Highlighted 'd' */}
          <div
            style={{
              background: "rgba(19, 66, 54, 0.58)",
              border: `1.5px solid ${
                dHighlight > 0.2
                  ? `rgba(255, 107, 61, ${0.35 + dHighlight * 0.5})`
                  : "rgba(202, 255, 133, 0.22)"
              }`,
              borderRadius: 24,
              padding: "30px 40px 36px",
              position: "relative",
              transform: `translate3d(0, ${(1 - rightCardP) * 32}px, 0) scale(${0.96 + rightCardP * 0.04})`,
              opacity: rightCardP,
              boxShadow:
                dHighlight > 0.1
                  ? `0 0 ${Math.round(dHighlight * 44)}px rgba(255, 107, 61, 0.22)`
                  : "none",
            }}
          >
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 22,
                fontWeight: 700,
                color: COLORS.forestMuted,
                letterSpacing: "0.08em",
                marginBottom: 18,
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
              }}
            >
              <span>题库参考答案</span>
              <span
                style={{
                  opacity: dHighlight,
                  transform: `translate3d(0, ${(1 - dHighlight) * 10}px, 0)`,
                  background: COLORS.terracottaGlow,
                  color: "#fff",
                  padding: "4px 16px",
                  borderRadius: 999,
                  fontSize: 22,
                  fontFamily: FONTS.sans,
                  fontWeight: 800,
                  letterSpacing: "0.02em",
                }}
              >
                只差一个字母 d
              </span>
            </div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 66,
                fontWeight: 700,
                letterSpacing: "-0.03em",
                color: COLORS.white,
                lineHeight: 1.15,
                display: "flex",
                alignItems: "baseline",
              }}
            >
              <span>\</span>
              <span
                style={{
                  display: "inline-block",
                  color: dHighlight > 0.15 ? "#ffffff" : COLORS.white,
                  background:
                    dHighlight > 0.1
                      ? `rgba(255, 107, 61, ${0.95 * dHighlight})`
                      : "transparent",
                  borderRadius: 12,
                  padding: `0 ${Math.round(dHighlight * 10)}px`,
                  margin: `0 ${Math.round(dHighlight * 4)}px`,
                  transform: `scale(${1 + dHighlight * 0.14})`,
                  boxShadow:
                    dHighlight > 0.1
                      ? `0 6px 24px rgba(255, 107, 61, ${0.55 * dHighlight})`
                      : "none",
                }}
              >
                d
              </span>
              <span>frac&#123;33&#125;&#123;100&#125;</span>
            </div>
          </div>
        </div>

        {/* Lower Stage: Verdict Statement + 4x4 Sample Matrix */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1.05fr 1fr",
            gap: 44,
            alignItems: "center",
            marginTop: 22,
            flex: 1,
          }}
        >
          {/* Left: Big Typography Flip */}
          <div style={{ display: "flex", flexDirection: "column", gap: 18 }}>
            <MaskedReveal progress={stmtP} offsetY={48}>
              <div
                style={{
                  fontSize: 56,
                  fontWeight: 800,
                  letterSpacing: "-0.02em",
                  color: COLORS.white,
                  lineHeight: 1.15,
                }}
              >
                16 次最终答案都对
              </div>
            </MaskedReveal>

            {/* Animated Verdict Flipper */}
            <div
              style={{
                position: "relative",
                height: 156,
                marginTop: 4,
              }}
            >
              {/* Before Flip: 原判 0 / 16 */}
              <div
                style={{
                  position: "absolute",
                  inset: 0,
                  display: "flex",
                  flexDirection: "column",
                  justifyContent: "center",
                  opacity: zeroSlam * (1 - flipMaster),
                  transform: `translate3d(0, ${(1 - zeroSlam) * 28 - flipMaster * 26}px, 0) scale(${0.92 + zeroSlam * 0.08})`,
                }}
              >
                <div
                  style={{
                    display: "inline-flex",
                    alignItems: "baseline",
                    gap: 20,
                  }}
                >
                  <span
                    style={{
                      fontSize: 48,
                      fontWeight: 800,
                      color: COLORS.terracottaGlow,
                    }}
                  >
                    原判
                  </span>
                  <span
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: 108,
                      fontWeight: 900,
                      color: COLORS.terracottaGlow,
                      letterSpacing: "-0.04em",
                      lineHeight: 1,
                    }}
                  >
                    0 / 16
                  </span>
                </div>
                <div
                  style={{
                    fontSize: 26,
                    color: "#f2a98f",
                    marginTop: 10,
                    fontWeight: 600,
                  }}
                >
                  字符串初筛把全部 16 次回答判为 0 分
                </div>
              </div>

              {/* After Flip: 精确值复核 16 / 16 */}
              <div
                style={{
                  position: "absolute",
                  inset: 0,
                  display: "flex",
                  flexDirection: "column",
                  justifyContent: "center",
                  opacity: flipMaster,
                  transform: `translate3d(0, ${(1 - flipMaster) * 32}px, 0)`,
                }}
              >
                <div
                  style={{
                    display: "inline-flex",
                    alignItems: "baseline",
                    gap: 20,
                  }}
                >
                  <span
                    style={{
                      fontSize: 44,
                      fontWeight: 800,
                      color: COLORS.lime,
                    }}
                  >
                    精确复核
                  </span>
                  <span
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: 108,
                      fontWeight: 900,
                      color: COLORS.lime,
                      letterSpacing: "-0.04em",
                      lineHeight: 1,
                      fontVariantNumeric: "tabular-nums",
                    }}
                  >
                    {verifiedCount} / 16
                  </span>
                </div>
                <div
                  style={{
                    fontSize: 26,
                    color: COLORS.forestSub,
                    marginTop: 10,
                    fontWeight: 600,
                  }}
                >
                  精确有理数核对 · 16 次最终答案全数通过
                </div>
              </div>
            </div>
          </div>

          {/* Right: 4x4 Interactive-Style Matrix of M266.00..M266.15 */}
          <div
            style={{
              position: "relative",
              background: "rgba(11, 36, 29, 0.72)",
              border: "1px solid rgba(202, 255, 133, 0.16)",
              borderRadius: 24,
              padding: 24,
              opacity: zeroSlam,
              transform: `scale(${0.95 + zeroSlam * 0.05})`,
              overflow: "hidden",
            }}
          >
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "repeat(4, 1fr)",
                gap: 12,
              }}
            >
              {SAMPLES.map((id, idx) => {
                const row = Math.floor(idx / 4);
                const col = idx % 4;
                const diagDelay = 135 + (row + col) * 4;
                const cellFlip = springProgress(frame, diagDelay, SPRING_SNAPPY);
                const isVerified = cellFlip > 0.5;
                const scalePop = 1 + Math.sin(cellFlip * Math.PI) * 0.1;

                return (
                  <div
                    key={id}
                    style={{
                      height: 76,
                      borderRadius: 14,
                      background: isVerified
                        ? "rgba(202, 255, 133, 0.16)"
                        : "rgba(232, 99, 53, 0.18)",
                      border: `1.5px solid ${
                        isVerified
                          ? "rgba(202, 255, 133, 0.65)"
                          : "rgba(255, 107, 61, 0.55)"
                      }`,
                      display: "flex",
                      flexDirection: "column",
                      alignItems: "center",
                      justifyContent: "center",
                      transform: `scale(${scalePop})`,
                    }}
                  >
                    <div
                      style={{
                        fontFamily: FONTS.mono,
                        fontSize: 16,
                        fontWeight: 600,
                        color: isVerified ? COLORS.forestSub : "#f3b39c",
                      }}
                    >
                      {id}
                    </div>
                    <div
                      style={{
                        fontFamily: FONTS.mono,
                        fontSize: 24,
                        fontWeight: 900,
                        color: isVerified ? COLORS.lime : COLORS.terracottaGlow,
                        marginTop: 2,
                      }}
                    >
                      {isVerified ? "✓ 1" : "✕ 0"}
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Subtle Electric Lime Scan Beam during flip */}
            {scanProgress > 0 && scanProgress < 1 && (
              <div
                style={{
                  position: "absolute",
                  top: 0,
                  bottom: 0,
                  left: `${scanProgress * 120 - 15}%`,
                  width: 90,
                  background:
                    "linear-gradient(90deg, transparent 0%, rgba(202, 255, 133, 0.42) 50%, transparent 100%)",
                  transform: "skewX(-18deg)",
                  pointerEvents: "none",
                }}
              />
            )}
          </div>
        </div>

        {/* Bottom Honest Grounding Ribbon */}
        <div
          style={{
            opacity: footReveal,
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            paddingTop: 14,
            borderTop: "1px solid rgba(202, 255, 133, 0.12)",
            fontSize: 22,
            color: COLORS.forestMuted,
            fontWeight: 500,
          }}
        >
          <span>
            真实数据：Qwen2.5-7B-Instruct 在 MATH-500 的 VSR 公开生成记录
          </span>
          <span style={{ fontFamily: FONTS.mono, color: COLORS.forestSub }}>
            原档案标明为字符串初筛 · 非官方榜单
          </span>
        </div>
      </div>
    </AbsoluteFill>
  );
};
