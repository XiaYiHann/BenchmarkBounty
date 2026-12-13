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

interface LedgerRow {
  actor: string;
  role: string;
  caseId: string;
  detail: string;
  badge: string;
  badgeBg: string;
  badgeInk: string;
  payout: string;
  payoutInk: string;
  enterFrame: number;
}

const ROWS: LedgerRow[] = [
  {
    actor: "Nova",
    role: "UID 1 · 挑战者",
    caseId: "M266.00",
    detail: "\\frac{33}{100}  vs  \\dfrac{33}{100}",
    badge: "首个有效证据",
    badgeBg: COLORS.emeraldSoft,
    badgeInk: COLORS.emerald,
    payout: "+70",
    payoutInk: COLORS.emerald,
    enterFrame: 30,
  },
  {
    actor: "Atlas",
    role: "UID 2 · 挑战者",
    caseId: "M162.00",
    detail: "\\frac{17}{50}  vs  \\dfrac{17}{50}",
    badge: "同一根因重复",
    badgeBg: "#e6ebe6",
    badgeInk: COLORS.paperSub,
    payout: "0",
    payoutInk: COLORS.paperMuted,
    enterFrame: 75,
  },
  {
    actor: "Atlas",
    role: "UID 2 · 挑战者",
    caseId: "M326.05",
    detail: "-0.09  vs  \\frac{9}{100}（原答确为错）",
    badge: "无效挑战 · 驳回",
    badgeBg: COLORS.terracottaSoft,
    badgeInk: COLORS.terracottaDeep,
    payout: "0",
    payoutInk: COLORS.terracottaDeep,
    enterFrame: 115,
  },
  {
    actor: "Iris",
    role: "UID 3 · 复核者",
    caseId: "v1 + v2",
    detail: "十进制交叉相乘 · 复核 5,709 × 2（每版 7.5）",
    badge: "双版全覆盖",
    badgeBg: COLORS.emeraldSoft,
    badgeInk: COLORS.emerald,
    payout: "+15",
    payoutInk: COLORS.forestBrand,
    enterFrame: 155,
  },
  {
    actor: "Orion",
    role: "UID 4 · 复核者",
    caseId: "v1 + v2",
    detail: "Math-Verify · 复核 5,709 × 2（每版 7.5）",
    badge: "双版全覆盖",
    badgeBg: COLORS.emeraldSoft,
    badgeInk: COLORS.emerald,
    payout: "+15",
    payoutInk: COLORS.forestBrand,
    enterFrame: 185,
  },
];

export const Act5BountyLedger: React.FC = () => {
  const frame = useCurrentFrame(); // 0..240 (global 810..1050)

  const headerP = easeOutCubic(frame, 0, 14);
  const titleP = springProgress(frame, 4, SPRING_CRISP);

  // Proportional escrow allocation bar animates live as rows settle!
  const wNova = easeOutCubic(frame, 32, 54) * 70;
  const wIris = easeOutCubic(frame, 157, 177) * 15;
  const wOrion = easeOutCubic(frame, 187, 206) * 15;
  const paidTotal = Math.round(wNova + wIris + wOrion);

  const footP = easeOutCubic(frame, 195, 212);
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
      <GridBackdrop dark={false} frame={frame + 810} />

      <TopTelemetryBar
        dark={false}
        sectionCode="04"
        sectionLabel="ANTI-SPAM BOUNTY MECHANISM · ESCROW SETTLEMENT"
        rightLabel="100 模拟积分 · 本地演示 · 无真实代币"
        opacity={headerP * (1 - exitWipe)}
      />

      <div
        style={{
          position: "absolute",
          top: 106,
          left: 88,
          right: 88,
          bottom: 44,
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          opacity: 1 - exitWipe,
          transform: `translate3d(0, ${-exitWipe * 36}px, 0)`,
        }}
      >
        {/* Title + Live Escrow Counter */}
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "flex-end",
          }}
        >
          <MaskedReveal progress={titleP} offsetY={48}>
            <div
              style={{
                fontSize: 56,
                fontWeight: 800,
                letterSpacing: "-0.03em",
                color: COLORS.paperInk,
              }}
            >
              只奖首个有效证据与双人独立复核
            </div>
          </MaskedReveal>
          <div
            style={{
              fontFamily: FONTS.mono,
              fontSize: 30,
              fontWeight: 800,
              color: COLORS.forestBrand,
              fontVariantNumeric: "tabular-nums",
            }}
          >
            已结算 {paidTotal} / 100 模拟积分
          </div>
        </div>

        {/* Live 100-Credit Proportional Allocation Bar */}
        <div
          style={{
            height: 46,
            borderRadius: 14,
            background: "#e1e8df",
            border: `1px solid ${COLORS.paperBorder}`,
            padding: 4,
            display: "flex",
            gap: 4,
            overflow: "hidden",
            marginTop: 10,
          }}
        >
          {wNova > 0.5 && (
            <div
              style={{
                width: `${wNova}%`,
                background: COLORS.forestBrand,
                borderRadius: 10,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                color: COLORS.lime,
                fontFamily: FONTS.mono,
                fontSize: 22,
                fontWeight: 800,
                whiteSpace: "nowrap",
                overflow: "hidden",
              }}
            >
              {wNova > 24 ? "Nova · 首份有效 70" : ""}
            </div>
          )}
          {wIris > 0.5 && (
            <div
              style={{
                width: `${wIris}%`,
                background: COLORS.emeraldMid,
                borderRadius: 10,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                color: COLORS.white,
                fontFamily: FONTS.mono,
                fontSize: 20,
                fontWeight: 800,
                whiteSpace: "nowrap",
                overflow: "hidden",
              }}
            >
              {wIris > 9 ? "Iris 15" : ""}
            </div>
          )}
          {wOrion > 0.5 && (
            <div
              style={{
                width: `${wOrion}%`,
                background: "#598c35",
                borderRadius: 10,
                display: "flex",
                alignItems: "center",
                justifyContent: "center",
                color: COLORS.white,
                fontFamily: FONTS.mono,
                fontSize: 20,
                fontWeight: 800,
                whiteSpace: "nowrap",
                overflow: "hidden",
              }}
            >
              {wOrion > 9 ? "Orion 15" : ""}
            </div>
          )}
        </div>

        {/* 5-Row Settlement Ledger */}
        <div
          style={{
            display: "flex",
            flexDirection: "column",
            gap: 13,
            marginTop: 14,
          }}
        >
          {ROWS.map((row) => {
            const rp = springProgress(frame, row.enterFrame, SPRING_SNAPPY);
            const isZero = row.payout === "0";
            return (
              <div
                key={`${row.actor}-${row.caseId}`}
                style={{
                  background: isZero ? "#f9faf8" : COLORS.paperCard,
                  border: `1.5px solid ${
                    isZero ? "#dce2da" : "#bdd2c2"
                  }`,
                  borderRadius: 18,
                  padding: "18px 28px",
                  display: "grid",
                  gridTemplateColumns: "220px 150px 1fr 230px 120px",
                  alignItems: "center",
                  gap: 18,
                  opacity: rp,
                  transform: `translate3d(${(1 - rp) * 34}px, 0, 0)`,
                  boxShadow: isZero
                    ? "none"
                    : "0 8px 22px rgba(14, 43, 34, 0.055)",
                }}
              >
                <div>
                  <div style={{ fontSize: 30, fontWeight: 800, color: COLORS.paperInk, lineHeight: 1.1 }}>
                    {row.actor}
                  </div>
                  <div style={{ fontFamily: FONTS.mono, fontSize: 17, color: COLORS.paperMuted, marginTop: 4 }}>
                    {row.role}
                  </div>
                </div>

                <div
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 24,
                    fontWeight: 700,
                    color: COLORS.forestBrand,
                    background: "#eef3ed",
                    padding: "6px 14px",
                    borderRadius: 10,
                    textAlign: "center",
                  }}
                >
                  {row.caseId}
                </div>

                <div
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 24,
                    fontWeight: 600,
                    color: COLORS.paperSub,
                    whiteSpace: "nowrap",
                    overflow: "hidden",
                    textOverflow: "ellipsis",
                  }}
                >
                  {row.detail}
                </div>

                <div style={{ display: "flex", justifyContent: "center" }}>
                  <span
                    style={{
                      background: row.badgeBg,
                      color: row.badgeInk,
                      padding: "8px 18px",
                      borderRadius: 999,
                      fontSize: 22,
                      fontWeight: 800,
                      whiteSpace: "nowrap",
                    }}
                  >
                    {row.badge}
                  </span>
                </div>

                <div
                  style={{
                    fontFamily: FONTS.mono,
                    fontSize: 44,
                    fontWeight: 900,
                    color: row.payoutInk,
                    textAlign: "right",
                    fontVariantNumeric: "tabular-nums",
                  }}
                >
                  {row.payout}
                </div>
              </div>
            );
          })}
        </div>

        {/* Bottom Mechanism Rule Summary */}
        <div
          style={{
            opacity: footP,
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            paddingTop: 10,
            borderTop: `1.5px solid ${COLORS.paperBorder}`,
            fontSize: 24,
            fontWeight: 700,
            color: COLORS.paperInk,
          }}
        >
          <span>同根因只奖一次，无效挑战得 0，查出问题和复核通过同样拿审计费</span>
          <span style={{ fontFamily: FONTS.mono, color: COLORS.emerald }}>
            70 + 0 + 0 + 15 + 15 = 100
          </span>
        </div>
      </div>

      {/* Dark Forest Wipe into Act 6 */}
      {exitWipe > 0 && (
        <div
          style={{
            position: "absolute",
            inset: 0,
            background: COLORS.forestDeep,
            clipPath: `inset(0 0 0 ${(1 - exitWipe) * 100}%)`,
            zIndex: 20,
          }}
        />
      )}
    </AbsoluteFill>
  );
};
