import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import {
  BrandLogoMark,
  COLORS,
  FONTS,
  GridBackdrop,
  MaskedReveal,
  SPRING_CRISP,
  SPRING_SMOOTH,
  SPRING_SNAPPY,
  easeInOutQuart,
  springProgress,
} from "../design";

export const Act2BrandReveal: React.FC = () => {
  const frame = useCurrentFrame(); // 0..150 (global 240..390)

  // Phase A: Provocative Question (0..58)
  const q1 = springProgress(frame, 4, SPRING_CRISP);
  const q2 = springProgress(frame, 20, SPRING_SNAPPY);
  const qExit = easeInOutQuart(frame, 50, 64);

  // Phase B: Brand Lockup (60..150)
  const brandIn = springProgress(frame, 60, SPRING_CRISP);
  const taglineIn = springProgress(frame, 76, SPRING_SMOOTH);
  const subIn = springProgress(frame, 92, SPRING_SMOOTH);
  const ruleWidth = interpolate(frame, [72, 102], [0, 520], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  // Exit to Light Paper (136..150)
  const exitWipe = easeInOutQuart(frame, 136, 150);

  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse 80% 70% at 50% 48%, #164f41 0%, ${COLORS.forestBrand} 46%, ${COLORS.forestDeep} 100%)`,
        fontFamily: FONTS.sans,
        color: COLORS.white,
        overflow: "hidden",
      }}
    >
      <GridBackdrop dark frame={frame + 240} />

      {/* Phase A: Big Question */}
      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: "center",
          padding: "0 110px",
          opacity: 1 - qExit,
          transform: `translate3d(0, ${-qExit * 60}px, 0) scale(${1 - qExit * 0.04})`,
          pointerEvents: "none",
        }}
      >
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 24,
            textAlign: "center",
          }}
        >
          <MaskedReveal progress={q1} offsetY={84}>
            <div
              style={{
                fontSize: 104,
                fontWeight: 800,
                letterSpacing: "-0.03em",
                color: COLORS.white,
                lineHeight: 1.12,
              }}
            >
              判分器错了，
            </div>
          </MaskedReveal>
          <MaskedReveal progress={q2} offsetY={96}>
            <div
              style={{
                fontSize: 112,
                fontWeight: 900,
                letterSpacing: "-0.03em",
                color: COLORS.lime,
                lineHeight: 1.12,
              }}
            >
              榜单还算数吗？
            </div>
          </MaskedReveal>
        </div>
      </AbsoluteFill>

      {/* Phase B: Brand Lockup */}
      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: "center",
          padding: "0 100px",
          opacity: brandIn * (1 - exitWipe),
          transform: `translate3d(0, ${(1 - brandIn) * 42}px, 0) scale(${0.96 + brandIn * 0.04})`,
        }}
      >
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 28,
          }}
        >
          <div
            style={{
              fontFamily: FONTS.mono,
              fontSize: 22,
              fontWeight: 700,
              color: COLORS.lime,
              letterSpacing: "0.22em",
              textTransform: "uppercase",
            }}
          >
            PROOF OF BENCHMARK INTEGRITY
          </div>

          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 30,
            }}
          >
            <BrandLogoMark size={104} inverted />
            <div
              style={{
                fontSize: 102,
                fontWeight: 800,
                letterSpacing: "-0.045em",
                color: COLORS.white,
                lineHeight: 1,
              }}
            >
              Benchmark Bounty
            </div>
          </div>

          {/* Precision Lime Divider */}
          <div
            style={{
              width: ruleWidth,
              height: 3,
              borderRadius: 2,
              background: `linear-gradient(90deg, transparent 0%, ${COLORS.lime} 50%, transparent 100%)`,
            }}
          />

          <MaskedReveal progress={taglineIn} offsetY={52}>
            <div
              style={{
                fontSize: 60,
                fontWeight: 700,
                letterSpacing: "-0.03em",
                color: COLORS.white,
              }}
            >
              Who benchmarks the{" "}
              <span style={{ color: COLORS.lime }}>benchmarks?</span>
            </div>
          </MaskedReveal>

          <div
            style={{
              marginTop: 8,
              opacity: subIn,
              transform: `translate3d(0, ${(1 - subIn) * 20}px, 0)`,
              padding: "16px 38px",
              borderRadius: 999,
              background: "rgba(202, 255, 133, 0.13)",
              border: "1.5px solid rgba(202, 255, 133, 0.36)",
              fontSize: 34,
              fontWeight: 700,
              color: COLORS.white,
              letterSpacing: "0.02em",
            }}
          >
            Benchmark 社区认证与激励子网
          </div>

          <div
            style={{
              opacity: subIn,
              transform: `translate3d(0, ${(1 - subIn) * 14}px, 0)`,
              fontFamily: FONTS.mono,
              fontSize: 22,
              fontWeight: 600,
              color: COLORS.forestMuted,
              letterSpacing: "0.04em",
            }}
          >
            Track 1 · Build a Subnet / 数据与模型评估 · 本地演示 · 模拟积分 · 无真实代币
          </div>
        </div>
      </AbsoluteFill>

      {/* Crisp Paper Wipe Curtain rising cleanly at end */}
      {exitWipe > 0 && (
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            bottom: 0,
            height: `${exitWipe * 100}%`,
            background: COLORS.paperBg,
            zIndex: 20,
          }}
        />
      )}
    </AbsoluteFill>
  );
};
