import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import {
  COLORS,
  FONTS,
  GridBackdrop,
  MaskedReveal,
  SPRING_CRISP,
  SPRING_SMOOTH,
  SPRING_SNAPPY,
  TopTelemetryBar,
  easeInOutQuart,
  easeOutCubic,
  springProgress,
} from "../design";

export const Act4ScoreShift: React.FC = () => {
  const frame = useCurrentFrame(); // 0..180 (global 630..810)

  const headerP = easeOutCubic(frame, 0, 14);
  const titleP = springProgress(frame, 4, SPRING_CRISP);
  const leftP = springProgress(frame, 18, SPRING_CRISP);
  const rightP = springProgress(frame, 34, SPRING_CRISP);
  const deltaP = springProgress(frame, 52, SPRING_SNAPPY);

  // Smooth score count-up from 77.28% -> 78.75% (frames 44..94)
  const shiftT = easeInOutQuart(frame, 44, 94);
  const animatedPct = interpolate(shiftT, [0, 1], [77.28, 78.75]);
  const animatedCount = Math.round(interpolate(shiftT, [0, 1], [4412, 4496]));

  // Linear precision gauge (honest labeled axis: 75.0% to 80.0%)
  const gaugeIn = springProgress(frame, 30, SPRING_SMOOTH);
  const pctToX = (pct: number) => ((pct - 75.0) / 5.0) * 100; // 75..80% -> 0..100%
  const baseX = pctToX(77.28); // 45.6%
  const targetX = pctToX(animatedPct); // 45.6% -> 75.0%

  const scopeP = easeOutCubic(frame, 96, 118);
  const exitWipe = easeInOutQuart(frame, 164, 180);

  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(155deg, ${COLORS.forestDeep} 0%, #0d2f26 100%)`,
        fontFamily: FONTS.sans,
        color: COLORS.white,
        overflow: "hidden",
      }}
    >
      <GridBackdrop dark frame={frame + 630} />

      <TopTelemetryBar
        dark
        sectionCode="03"
        sectionLabel="LOCAL SCORE RE-CHECK · EXACT RATIONAL SUBSET"
        rightLabel="5,709 份可核对回答 · 367 道题"
        opacity={headerP * (1 - exitWipe)}
      />

      <div
        style={{
          position: "absolute",
          top: 112,
          left: 88,
          right: 88,
          bottom: 50,
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          opacity: 1 - exitWipe,
          transform: `translate3d(0, ${-exitWipe * 40}px, 0)`,
        }}
      >
        <MaskedReveal progress={titleP} offsetY={52}>
          <div
            style={{
              fontSize: 62,
              fontWeight: 800,
              letterSpacing: "-0.03em",
              color: COLORS.white,
            }}
          >
            同一批回答，仅更换判分规则
          </div>
        </MaskedReveal>

        {/* Big Side-by-Side Comparison Panels */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 280px 1fr",
            gap: 24,
            alignItems: "center",
            marginTop: 10,
          }}
        >
          {/* Original String Grader */}
          <div
            style={{
              background: "rgba(19, 66, 54, 0.45)",
              border: "1.5px solid rgba(197, 220, 208, 0.22)",
              borderRadius: 28,
              padding: "38px 44px",
              opacity: leftP,
              transform: `translate3d(0, ${(1 - leftP) * 32}px, 0)`,
            }}
          >
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 23,
                fontWeight: 700,
                color: COLORS.forestMuted,
                letterSpacing: "0.06em",
              }}
            >
              V1 · 原档案字符串初筛
            </div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 122,
                fontWeight: 800,
                color: COLORS.white,
                letterSpacing: "-0.045em",
                lineHeight: 1.05,
                marginTop: 14,
                fontVariantNumeric: "tabular-nums",
              }}
            >
              77.28%
            </div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 32,
                fontWeight: 600,
                color: COLORS.forestSub,
                marginTop: 14,
              }}
            >
              4,412 / 5,709 份通过
            </div>
          </div>

          {/* Center Delta Bridge */}
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              justifyContent: "center",
              gap: 14,
              opacity: deltaP,
              transform: `scale(${0.86 + deltaP * 0.14})`,
            }}
          >
            <div
              style={{
                background: COLORS.lime,
                color: COLORS.forestDeep,
                fontFamily: FONTS.mono,
                fontSize: 36,
                fontWeight: 900,
                padding: "12px 24px",
                borderRadius: 16,
                boxShadow: "0 12px 34px rgba(202, 255, 133, 0.34)",
                whiteSpace: "nowrap",
              }}
            >
              +1.47 pp
            </div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 44,
                fontWeight: 900,
                color: COLORS.lime,
                lineHeight: 1,
              }}
            >
              ───→
            </div>
            <div
              style={{
                fontSize: 25,
                fontWeight: 700,
                color: COLORS.limeSoft,
                whiteSpace: "nowrap",
              }}
            >
              挽回 +84 条等值回答
            </div>
          </div>

          {/* Local Corrected Grader */}
          <div
            style={{
              background: "rgba(202, 255, 133, 0.08)",
              border: `2px solid ${COLORS.lime}`,
              borderRadius: 28,
              padding: "38px 44px",
              opacity: rightP,
              transform: `translate3d(0, ${(1 - rightP) * 32}px, 0)`,
              boxShadow: "0 20px 54px rgba(202, 255, 133, 0.12)",
            }}
          >
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 23,
                fontWeight: 700,
                color: COLORS.lime,
                letterSpacing: "0.06em",
              }}
            >
              V2 · 本地精确有理数修正
            </div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 122,
                fontWeight: 900,
                color: COLORS.lime,
                letterSpacing: "-0.045em",
                lineHeight: 1.05,
                marginTop: 14,
                fontVariantNumeric: "tabular-nums",
              }}
            >
              {animatedPct.toFixed(2)}%
            </div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 32,
                fontWeight: 700,
                color: COLORS.white,
                marginTop: 14,
                fontVariantNumeric: "tabular-nums",
              }}
            >
              {animatedCount.toLocaleString()} / 5,709 份通过
            </div>
          </div>
        </div>

        {/* Magnified Precision Axis (75.0% — 80.0%) */}
        <div
          style={{
            background: "rgba(11, 36, 29, 0.72)",
            border: "1px solid rgba(202, 255, 133, 0.16)",
            borderRadius: 22,
            padding: "26px 36px 24px",
            opacity: gaugeIn,
            transform: `translate3d(0, ${(1 - gaugeIn) * 24}px, 0)`,
          }}
        >
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              marginBottom: 16,
            }}
          >
            <span style={{ fontSize: 24, fontWeight: 700, color: COLORS.forestSub }}>
              局部放大刻度（75.0% – 80.0% 区间）
            </span>
            <span style={{ fontFamily: FONTS.mono, fontSize: 22, color: COLORS.lime, fontWeight: 700 }}>
              本批数值判定 0 误放 · 仅修正 84 条等值误拒
            </span>
          </div>

          <div
            style={{
              position: "relative",
              height: 40,
              borderRadius: 10,
              background: "rgba(255,255,255,0.06)",
              overflow: "hidden",
            }}
          >
            {/* Baseline 75% -> 77.28% */}
            <div
              style={{
                position: "absolute",
                left: 0,
                top: 0,
                bottom: 0,
                width: `${baseX}%`,
                background: "rgba(197, 220, 208, 0.28)",
              }}
            />
            {/* Recovered Delta Segment 77.28% -> 78.75% */}
            <div
              style={{
                position: "absolute",
                left: `${baseX}%`,
                top: 0,
                bottom: 0,
                width: `${Math.max(0, targetX - baseX)}%`,
                background: `linear-gradient(90deg, ${COLORS.limeDark} 0%, ${COLORS.lime} 100%)`,
                boxShadow: "0 0 24px rgba(202, 255, 133, 0.55)",
              }}
            />
            {/* Tick markers */}
            {[76, 77, 78, 79].map((tick) => (
              <div
                key={tick}
                style={{
                  position: "absolute",
                  left: `${pctToX(tick)}%`,
                  top: 0,
                  bottom: 0,
                  width: 1,
                  background: "rgba(255,255,255,0.18)",
                }}
              />
            ))}
          </div>

          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              marginTop: 10,
              fontFamily: FONTS.mono,
              fontSize: 20,
              color: COLORS.forestMuted,
              fontWeight: 600,
            }}
          >
            <span>75.0%</span>
            <span>76.0%</span>
            <span>77.0%</span>
            <span>78.0%</span>
            <span>79.0%</span>
            <span>80.0%</span>
          </div>
        </div>

        {/* Strict Honesty Scope Banner */}
        <div
          style={{
            opacity: scopeP,
            background: "rgba(255, 240, 220, 0.08)",
            border: "1px solid rgba(232, 196, 142, 0.32)",
            borderRadius: 16,
            padding: "16px 26px",
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            fontSize: 25,
            fontWeight: 600,
            color: "#f7dec0",
          }}
        >
          <span>
            限定口径：仅覆盖 5,709 份精确有理数可核对回答（367 道题），并非全榜成绩
          </span>
          <span style={{ fontFamily: FONTS.mono, fontSize: 22, color: COLORS.lime }}>
            LOCAL SUBSET ONLY
          </span>
        </div>
      </div>

      {/* Paper Wipe Curtain into Act 5 */}
      {exitWipe > 0 && (
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: 0,
            height: `${exitWipe * 100}%`,
            background: COLORS.paperBg,
            zIndex: 20,
          }}
        />
      )}
    </AbsoluteFill>
  );
};
