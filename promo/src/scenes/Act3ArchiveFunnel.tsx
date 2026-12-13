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

const BREAKDOWN = [
  {
    count: 50,
    pct: "59.5%",
    label: "分数排版差异",
    example: "\\frac{33}{100}  vs  \\dfrac{33}{100}",
    color: COLORS.forestBrand,
    textColor: COLORS.white,
    pillBg: "#e3eee7",
    pillInk: COLORS.forestBrand,
  },
  {
    count: 23,
    pct: "27.4%",
    label: "小数与分数等值",
    example: "0.09  vs  \\frac{9}{100}",
    color: COLORS.emeraldMid,
    textColor: COLORS.white,
    pillBg: "#e2f1db",
    pillInk: COLORS.emerald,
  },
  {
    count: 11,
    pct: "13.1%",
    label: "未约分等值分数",
    example: "未化最简分数（如等值比例）",
    color: COLORS.terracotta,
    textColor: COLORS.white,
    pillBg: COLORS.terracottaSoft,
    pillInk: COLORS.terracottaDeep,
  },
];

export const Act3ArchiveFunnel: React.FC = () => {
  const frame = useCurrentFrame(); // 0..240 (global 390..630)

  const headerP = easeOutCubic(frame, 0, 14);
  const titleP = springProgress(frame, 4, SPRING_CRISP);

  // Funnel 3 pillars staggered on beats
  const c1 = springProgress(frame, 14, SPRING_CRISP);
  const c2 = springProgress(frame, 36, SPRING_CRISP);
  const c3 = springProgress(frame, 58, SPRING_SNAPPY);

  // Animated roll-up integers
  const nTotal = Math.round(interpolate(frame, [14, 42], [0, 8000], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const nScope = Math.round(interpolate(frame, [36, 66], [0, 5709], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));
  const nErr = Math.round(interpolate(frame, [58, 86], [0, 84], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }));

  // Breakdown bar expansion
  const barReveal = springProgress(frame, 102, SPRING_SMOOTH);
  const seg1W = easeOutCubic(frame, 106, 134) * (50 / 84) * 100;
  const seg2W = easeOutCubic(frame, 118, 144) * (23 / 84) * 100;
  const seg3W = easeOutCubic(frame, 128, 152) * (11 / 84) * 100;

  const footP = easeOutCubic(frame, 160, 182);
  const exitWipe = easeInOutQuart(frame, 224, 240);

  return (
    <AbsoluteFill
      style={{
        background: COLORS.paperBg,
        fontFamily: FONTS.sans,
        color: COLORS.paperInk,
        overflow: "hidden",
      }}
    >
      <GridBackdrop dark={false} frame={frame + 390} />

      <TopTelemetryBar
        dark={false}
        sectionCode="02"
        sectionLabel="REAL ARCHIVE AUDIT · Qwen2.5-7B-Instruct × MATH-500"
        rightLabel="VSR 公开生成记录（原标字符串初筛）"
        opacity={headerP * (1 - exitWipe)}
      />

      <div
        style={{
          position: "absolute",
          top: 110,
          left: 88,
          right: 88,
          bottom: 48,
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          opacity: 1 - exitWipe,
          transform: `translate3d(0, ${-exitWipe * 36}px, 0)`,
        }}
      >
        {/* Main Title */}
        <MaskedReveal progress={titleP} offsetY={50}>
          <div
            style={{
              display: "flex",
              alignItems: "baseline",
              justifyContent: "space-between",
            }}
          >
            <div
              style={{
                fontSize: 60,
                fontWeight: 800,
                letterSpacing: "-0.03em",
                color: COLORS.paperInk,
              }}
            >
              8,000 份真实回答中的等值误拒
            </div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 23,
                fontWeight: 700,
                color: COLORS.emerald,
                background: COLORS.paperTagBg,
                padding: "8px 18px",
                borderRadius: 10,
              }}
            >
              Math-Verify 0.9.0 独立核对 · 本批数值判定 0 误放
            </div>
          </div>
        </MaskedReveal>

        {/* 3-Step Funnel Cards */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 48px 1fr 48px 1fr",
            alignItems: "center",
            marginTop: 14,
          }}
        >
          {/* Card 1 */}
          <div
            style={{
              background: COLORS.paperCard,
              border: `1.5px solid ${COLORS.paperBorder}`,
              borderRadius: 24,
              padding: "28px 34px",
              opacity: c1,
              transform: `translate3d(0, ${(1 - c1) * 32}px, 0)`,
              boxShadow: "0 12px 30px rgba(14, 43, 34, 0.05)",
            }}
          >
            <div style={{ fontSize: 24, fontWeight: 700, color: COLORS.paperMuted }}>
              VSR 公开生成总量
            </div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 92,
                fontWeight: 800,
                color: COLORS.paperInk,
                letterSpacing: "-0.04em",
                lineHeight: 1.08,
                marginTop: 6,
                fontVariantNumeric: "tabular-nums",
              }}
            >
              {nTotal.toLocaleString()}
            </div>
            <div style={{ fontSize: 24, color: COLORS.paperSub, marginTop: 8, fontWeight: 500 }}>
              份 Qwen2.5-7B 真实回答
            </div>
          </div>

          <div
            style={{
              textAlign: "center",
              fontSize: 38,
              fontWeight: 800,
              color: COLORS.paperMuted,
              opacity: c2,
            }}
          >
            →
          </div>

          {/* Card 2 */}
          <div
            style={{
              background: COLORS.paperCard,
              border: `1.5px solid #b9cfbf`,
              borderRadius: 24,
              padding: "28px 34px",
              opacity: c2,
              transform: `translate3d(0, ${(1 - c2) * 32}px, 0)`,
              boxShadow: "0 12px 30px rgba(14, 43, 34, 0.05)",
            }}
          >
            <div style={{ fontSize: 24, fontWeight: 700, color: COLORS.emerald }}>
              精确有理数可核对子集
            </div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 92,
                fontWeight: 800,
                color: COLORS.forestBrand,
                letterSpacing: "-0.04em",
                lineHeight: 1.08,
                marginTop: 6,
                fontVariantNumeric: "tabular-nums",
              }}
            >
              {nScope.toLocaleString()}
            </div>
            <div style={{ fontSize: 24, color: COLORS.paperSub, marginTop: 8, fontWeight: 600 }}>
              覆盖 <strong style={{ color: COLORS.paperInk }}>367 道题</strong> · 精确有理数子集
            </div>
          </div>

          <div
            style={{
              textAlign: "center",
              fontSize: 38,
              fontWeight: 800,
              color: COLORS.terracotta,
              opacity: c3,
            }}
          >
            →
          </div>

          {/* Card 3: 84 Misjudgments */}
          <div
            style={{
              background: COLORS.terracottaSoft,
              border: `2px solid ${COLORS.terracotta}`,
              borderRadius: 24,
              padding: "28px 34px",
              opacity: c3,
              transform: `translate3d(0, ${(1 - c3) * 32}px, 0) scale(${0.96 + c3 * 0.04})`,
              boxShadow: "0 16px 36px rgba(217, 86, 38, 0.14)",
            }}
          >
            <div style={{ fontSize: 24, fontWeight: 800, color: COLORS.terracottaDeep }}>
              确认等值误拒
            </div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 92,
                fontWeight: 900,
                color: COLORS.terracottaDeep,
                letterSpacing: "-0.04em",
                lineHeight: 1.08,
                marginTop: 6,
                fontVariantNumeric: "tabular-nums",
              }}
            >
              {nErr}
              <span style={{ fontSize: 36, fontWeight: 700, marginLeft: 8 }}>条</span>
            </div>
            <div style={{ fontSize: 24, color: COLORS.terracottaDeep, marginTop: 8, fontWeight: 700 }}>
              集中于 9 道题 · 同一字符串初筛根因
            </div>
          </div>
        </div>

        {/* Proportional Segmented Bar + 3 Real Category Cards */}
        <div
          style={{
            background: COLORS.paperCard,
            border: `1.5px solid ${COLORS.paperBorder}`,
            borderRadius: 24,
            padding: "26px 34px 28px",
            opacity: barReveal,
            transform: `translate3d(0, ${(1 - barReveal) * 28}px, 0)`,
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
            <div style={{ fontSize: 26, fontWeight: 800, color: COLORS.paperInk }}>
              84 条等值误拒按格式归类（全部为数学精确等价）
            </div>
            <div style={{ fontFamily: FONTS.mono, fontSize: 22, fontWeight: 700, color: COLORS.paperMuted }}>
              50 + 23 + 11 = 84
            </div>
          </div>

          {/* Stacked Bar */}
          <div
            style={{
              height: 54,
              borderRadius: 14,
              background: "#e7ece5",
              overflow: "hidden",
              display: "flex",
              gap: 4,
              padding: 4,
            }}
          >
            <div
              style={{
                width: `${seg1W}%`,
                background: COLORS.forestBrand,
                borderRadius: 10,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                color: COLORS.lime,
                fontFamily: FONTS.mono,
                fontSize: 24,
                fontWeight: 800,
                overflow: "hidden",
                whiteSpace: "nowrap",
              }}
            >
              {seg1W > 18 ? "50 · 排版" : ""}
            </div>
            <div
              style={{
                width: `${seg2W}%`,
                background: COLORS.emeraldMid,
                borderRadius: 10,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                color: COLORS.white,
                fontFamily: FONTS.mono,
                fontSize: 24,
                fontWeight: 800,
                overflow: "hidden",
                whiteSpace: "nowrap",
              }}
            >
              {seg2W > 12 ? "23 · 小数" : ""}
            </div>
            <div
              style={{
                width: `${seg3W}%`,
                background: COLORS.terracotta,
                borderRadius: 10,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                color: COLORS.white,
                fontFamily: FONTS.mono,
                fontSize: 23,
                fontWeight: 800,
                overflow: "hidden",
                whiteSpace: "nowrap",
              }}
            >
              {seg3W > 9 ? "11 · 未约分" : ""}
            </div>
          </div>

          {/* 3 Category Details */}
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "1.15fr 1fr 0.95fr",
              gap: 24,
              marginTop: 22,
            }}
          >
            {BREAKDOWN.map((b, i) => {
              const cardP = springProgress(frame, 126 + i * 10, SPRING_CRISP);
              return (
                <div
                  key={b.label}
                  style={{
                    borderLeft: `5px solid ${b.color}`,
                    paddingLeft: 18,
                    opacity: cardP,
                    transform: `translate3d(0, ${(1 - cardP) * 18}px, 0)`,
                  }}
                >
                  <div style={{ display: "flex", alignItems: "baseline", gap: 12 }}>
                    <span
                      style={{
                        fontFamily: FONTS.mono,
                        fontSize: 44,
                        fontWeight: 900,
                        color: b.color,
                        lineHeight: 1,
                      }}
                    >
                      {b.count}
                    </span>
                    <span style={{ fontSize: 26, fontWeight: 800, color: COLORS.paperInk }}>
                      {b.label}
                    </span>
                    <span
                      style={{
                        fontFamily: FONTS.mono,
                        fontSize: 20,
                        fontWeight: 700,
                        color: COLORS.paperMuted,
                      }}
                    >
                      {b.pct}
                    </span>
                  </div>
                  <div
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: 21,
                      color: COLORS.paperSub,
                      marginTop: 8,
                      fontWeight: 600,
                    }}
                  >
                    {b.example}
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* Bottom Honesty Bar */}
        <div
          style={{
            opacity: footP,
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            fontSize: 22,
            color: COLORS.paperSub,
            fontWeight: 600,
          }}
        >
          <span>来源：HuggingFaceH4/MATH-500 × YYYYYYibo/VSR-MATH500-Qwen2.5-7B-Rollouts</span>
          <span style={{ color: COLORS.paperInk }}>
            原档案本为字符串初筛 · 非模型作弊 · 非官方榜单失误
          </span>
        </div>
      </div>

      {/* Dark Curtain Wipe into Act 4 */}
      {exitWipe > 0 && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: COLORS.forestDeep,
            clipPath: `inset(0 ${(1 - exitWipe) * 100}% 0 0)`,
            zIndex: 20,
          }}
        />
      )}
    </AbsoluteFill>
  );
};
