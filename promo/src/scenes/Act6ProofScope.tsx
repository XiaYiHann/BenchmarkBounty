import React from "react";
import { AbsoluteFill, useCurrentFrame } from "remotion";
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

export const Act6ProofScope: React.FC = () => {
  const frame = useCurrentFrame(); // 0..210 (global 1050..1260)

  const headerP = easeOutCubic(frame, 0, 14);
  const titleP = springProgress(frame, 4, SPRING_CRISP);

  // Beat 22: v1 fix -> v2 re-audit flow bar
  const flowP = springProgress(frame, 18, SPRING_CRISP);
  // Beat 45 (global 1095): Verification Seal Stamp lands on exact audio hit!
  const stampP = springProgress(frame, 45, SPRING_SNAPPY);
  const stampScale = 1.42 - stampP * 0.42;

  // 3 big concise takeaway lines staggered cleanly
  const line1P = springProgress(frame, 52, SPRING_CRISP);
  const line2P = springProgress(frame, 70, SPRING_CRISP);
  const line3P = springProgress(frame, 88, SPRING_CRISP);

  // 2 distinct real abbreviated IDs (Challenge Sig vs Scoped Cert ID)
  const proofP = springProgress(frame, 108, SPRING_CRISP);

  const exitP = easeInOutQuart(frame, 194, 210);

  return (
    <AbsoluteFill
      style={{
        background: `linear-gradient(155deg, ${COLORS.forestDeep} 0%, #0d2e25 100%)`,
        fontFamily: FONTS.sans,
        color: COLORS.white,
        overflow: "hidden",
      }}
    >
      <GridBackdrop dark frame={frame + 1050} />

      <TopTelemetryBar
        dark
        sectionCode="05"
        sectionLabel="RE-AUDIT AFTER FIX · VERIFIABLE PROOF & SCOPE"
        rightLabel="V2 复审认证 · 透明边界"
        opacity={headerP * (1 - exitP)}
      />

      <div
        style={{
          position: "absolute",
          top: 114,
          left: 88,
          right: 88,
          bottom: 50,
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          opacity: 1 - exitP,
          transform: `translate3d(0, ${-exitP * 38}px, 0)`,
        }}
      >
        {/* Hero Headline + Verification Seal */}
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 32,
          }}
        >
          <div>
            <MaskedReveal progress={titleP} offsetY={58}>
              <div
                style={{
                  fontSize: 74,
                  fontWeight: 900,
                  letterSpacing: "-0.035em",
                  color: COLORS.white,
                  lineHeight: 1.08,
                }}
              >
                修复后，还要<span style={{ color: COLORS.lime }}>重新审计</span>
              </div>
            </MaskedReveal>
            <div
              style={{
                opacity: flowP,
                transform: `translate3d(0, ${(1 - flowP) * 18}px, 0)`,
                marginTop: 14,
                fontFamily: FONTS.sans,
                fontSize: 29,
                fontWeight: 600,
                color: COLORS.forestSub,
                letterSpacing: "0.01em",
              }}
            >
              v1 查出偏差 → 发布本地修正 v2 → 双人重新复核全部 5,709 条 → 签发限定证书
            </div>
          </div>

          {/* Crisp Verification Stamp */}
          <div
            style={{
              opacity: stampP,
              transform: `scale(${stampScale}) rotate(-5deg)`,
              border: `3.5px solid ${COLORS.lime}`,
              background: "rgba(202, 255, 133, 0.14)",
              color: COLORS.lime,
              borderRadius: 18,
              padding: "16px 30px",
              fontFamily: FONTS.mono,
              fontSize: 30,
              fontWeight: 900,
              letterSpacing: "0.08em",
              boxShadow: "0 0 36px rgba(202, 255, 133, 0.30)",
              flexShrink: 0,
            }}
          >
            V2 复审通过 ✓
          </div>
        </div>

        {/* 3 Large, Scannable Core Facts (Big-Screen Legible) */}
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            gap: 20,
            marginTop: 14,
          }}
        >
          {[
            {
              p: line1P,
              tag: "复审达标",
              tagBg: COLORS.lime,
              tagInk: COLORS.forestDeep,
              text: "5,709 条全部复核 · 2 个复核身份 · 0 个未解决根因",
              textColor: COLORS.white,
              borderColor: "rgba(202, 255, 133, 0.42)",
              bg: "rgba(19, 66, 54, 0.62)",
            },
            {
              p: line2P,
              tag: "社区认证",
              tagBg: "rgba(197, 220, 208, 0.22)",
              tagInk: COLORS.limeSoft,
              text: "社区认证绑定本版最终数值与范围，可撤销",
              textColor: COLORS.white,
              borderColor: "rgba(202, 255, 133, 0.32)",
              bg: "rgba(19, 66, 54, 0.48)",
            },
            {
              p: line3P,
              tag: "运行边界",
              tagBg: "rgba(247, 212, 163, 0.22)",
              tagInk: "#f7d4a3",
              text: "Bittensor SDK 本地验签 · 本地演示 · 模拟积分 · 无真实代币",
              textColor: "#fdf3e6",
              borderColor: "rgba(247, 212, 163, 0.35)",
              bg: "rgba(11, 36, 29, 0.68)",
            },
          ].map((item) => (
            <div
              key={item.tag}
              style={{
                opacity: item.p,
                transform: `translate3d(${(1 - item.p) * 32}px, 0, 0)`,
                background: item.bg,
                border: `1.5px solid ${item.borderColor}`,
                borderRadius: 22,
                padding: "24px 34px",
                display: "flex",
                alignItems: "center",
                gap: 28,
              }}
            >
              <span
                style={{
                  background: item.tagBg,
                  color: item.tagInk,
                  fontSize: 24,
                  fontWeight: 900,
                  padding: "8px 20px",
                  borderRadius: 10,
                  letterSpacing: "0.04em",
                  flexShrink: 0,
                }}
              >
                {item.tag}
              </span>
              <span
                style={{
                  fontSize: 38,
                  fontWeight: 800,
                  color: item.textColor,
                  letterSpacing: "-0.015em",
                  lineHeight: 1.2,
                }}
              >
                {item.text}
              </span>
            </div>
          ))}
        </div>

        {/* Distinct Real Abbreviated Artifacts: Challenge Signature vs v2 Certificate ID */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr",
            gap: 28,
            opacity: proofP,
            transform: `translate3d(0, ${(1 - proofP) * 24}px, 0)`,
          }}
        >
          {/* Artifact 1: Nova's Challenge Signature (NOT certificate issuer signature) */}
          <div
            style={{
              background: "rgba(7, 28, 22, 0.72)",
              border: "1.5px solid rgba(197, 220, 208, 0.24)",
              borderRadius: 20,
              padding: "22px 30px",
            }}
          >
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                marginBottom: 10,
              }}
            >
              <span
                style={{
                  fontSize: 24,
                  fontWeight: 800,
                  color: COLORS.forestSub,
                }}
              >
                Nova 挑战签名（v1 · M266.00）
              </span>
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 20,
                  fontWeight: 700,
                  color: COLORS.lime,
                }}
              >
                sdk_verified: true
              </span>
            </div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 32,
                fontWeight: 700,
                color: COLORS.white,
                letterSpacing: "-0.02em",
              }}
            >
              0x38c69a...84b6b80
            </div>
          </div>

          {/* Artifact 2: v2 Scoped Certificate ID */}
          <div
            style={{
              background: "rgba(7, 28, 22, 0.72)",
              border: "1.5px solid rgba(202, 255, 133, 0.42)",
              borderRadius: 20,
              padding: "22px 30px",
            }}
          >
            <div
              style={{
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
                marginBottom: 10,
              }}
            >
              <span
                style={{
                  fontSize: 24,
                  fontWeight: 800,
                  color: COLORS.lime,
                }}
              >
                v2 限定证书编号（复审签发）
              </span>
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 20,
                  fontWeight: 700,
                  color: COLORS.forestSub,
                }}
              >
                权重 70 / 15 / 15
              </span>
            </div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 32,
                fontWeight: 700,
                color: COLORS.limeSoft,
                letterSpacing: "-0.02em",
              }}
            >
              3358845a...161d56e9
            </div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
