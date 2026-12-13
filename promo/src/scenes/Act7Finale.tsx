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
  easeOutCubic,
  springProgress,
} from "../design";

export const Act7Finale: React.FC = () => {
  const frame = useCurrentFrame(); // 0..180 (global 1260..1440)

  const badgeP = springProgress(frame, 6, SPRING_CRISP);
  const titleP = springProgress(frame, 18, SPRING_CRISP);
  const mottoP = springProgress(frame, 34, SPRING_SMOOTH);
  const lineW = interpolate(frame, [44, 78], [0, 560], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });
  const cnCloserP = springProgress(frame, 54, SPRING_SMOOTH);
  const metaP = springProgress(frame, 70, SPRING_SMOOTH);
  const footerP = easeOutCubic(frame, 82, 106);

  const ringRot = frame * 0.22;

  const endFade = interpolate(frame, [162, 179], [1, 0], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse 75% 65% at 50% 44%, #164f40 0%, ${COLORS.forestBrand} 38%, ${COLORS.forestDeep} 100%)`,
        fontFamily: FONTS.sans,
        color: COLORS.white,
        overflow: "hidden",
      }}
    >
      <GridBackdrop dark frame={frame + 1260} />

      {/* Concentric geometric calibration ring */}
      <svg
        width={920}
        height={920}
        viewBox="0 0 920 920"
        style={{
          position: "absolute",
          left: "50%",
          top: "50%",
          transform: `translate(-50%, -50%) rotate(${ringRot}deg)`,
          opacity: badgeP * 0.22 * endFade,
          pointerEvents: "none",
        }}
      >
        <circle
          cx={460}
          cy={460}
          r={380}
          fill="none"
          stroke={COLORS.lime}
          strokeWidth={1.2}
          strokeDasharray="6 14"
        />
        <circle
          cx={460}
          cy={460}
          r={435}
          fill="none"
          stroke={COLORS.forestSub}
          strokeWidth={0.8}
          strokeDasharray="2 24"
        />
      </svg>

      <AbsoluteFill
        style={{
          justifyContent: "center",
          alignItems: "center",
          padding: "0 100px 44px",
          opacity: endFade,
        }}
      >
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 22,
            textAlign: "center",
          }}
        >
          {/* Emblem */}
          <div
            style={{
              opacity: badgeP,
              transform: `scale(${0.75 + badgeP * 0.25})`,
            }}
          >
            <BrandLogoMark size={108} inverted />
          </div>

          {/* Brand Title */}
          <MaskedReveal progress={titleP} offsetY={60}>
            <div
              style={{
                fontSize: 106,
                fontWeight: 900,
                letterSpacing: "-0.045em",
                color: COLORS.white,
                lineHeight: 1.02,
              }}
            >
              Benchmark Bounty
            </div>
          </MaskedReveal>

          {/* English Brand Question */}
          <MaskedReveal progress={mottoP} offsetY={44}>
            <div
              style={{
                fontSize: 54,
                fontWeight: 700,
                letterSpacing: "-0.025em",
                color: COLORS.white,
              }}
            >
              Who benchmarks the{" "}
              <span style={{ color: COLORS.lime }}>benchmarks?</span>
            </div>
          </MaskedReveal>

          {/* Expanding Lime Divider */}
          <div
            style={{
              width: lineW,
              height: 3,
              borderRadius: 2,
              background: `linear-gradient(90deg, transparent 0%, ${COLORS.lime} 50%, transparent 100%)`,
              marginTop: 4,
            }}
          />

          {/* Core Chinese Value Proposition */}
          <MaskedReveal progress={cnCloserP} offsetY={42}>
            <div
              style={{
                fontSize: 52,
                fontWeight: 800,
                color: COLORS.limeSoft,
                letterSpacing: "0.02em",
                marginTop: 4,
              }}
            >
              悬赏买审计，认证靠证据
            </div>
          </MaskedReveal>

          {/* Positioning + Track & Direction Pills */}
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 18,
              marginTop: 12,
              opacity: metaP,
              transform: `translate3d(0, ${(1 - metaP) * 18}px, 0)`,
            }}
          >
            <div
              style={{
                padding: "12px 26px",
                borderRadius: 999,
                background: "rgba(255, 255, 255, 0.08)",
                border: "1px solid rgba(197, 220, 208, 0.28)",
                fontSize: 25,
                fontWeight: 700,
                color: COLORS.white,
              }}
            >
              Benchmark 社区认证与激励子网
            </div>
            <div
              style={{
                padding: "12px 26px",
                borderRadius: 999,
                background: "rgba(202, 255, 133, 0.12)",
                border: "1px solid rgba(202, 255, 133, 0.36)",
                fontFamily: FONTS.mono,
                fontSize: 23,
                fontWeight: 700,
                color: COLORS.lime,
              }}
            >
              Track 1 · Build a Subnet / 数据与模型评估
            </div>
          </div>
        </div>
      </AbsoluteFill>

      {/* Clean Attribution + Unified Honesty Short Note */}
      <div
        style={{
          position: "absolute",
          bottom: 42,
          left: 88,
          right: 88,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          opacity: footerP * endFade,
          paddingTop: 16,
          borderTop: "1px solid rgba(202, 255, 133, 0.14)",
        }}
      >
        <div
          style={{
            fontFamily: FONTS.mono,
            fontSize: 26,
            fontWeight: 800,
            color: COLORS.white,
            letterSpacing: "0.04em",
          }}
        >
          EthanXIA
        </div>
        <div
          style={{
            fontFamily: FONTS.mono,
            fontSize: 22,
            fontWeight: 600,
            color: COLORS.forestSub,
            letterSpacing: "0.03em",
          }}
        >
          本地演示 · 模拟积分 · 无真实代币
        </div>
      </div>
    </AbsoluteFill>
  );
};
