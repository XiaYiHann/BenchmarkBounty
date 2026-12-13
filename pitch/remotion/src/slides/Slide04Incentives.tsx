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
import { INCENTIVE_LEDGER } from "../data";

export const SLIDE_04_DURATION = 72;

const RULES = [
  {
    num: "01",
    title: "重复提交无奖励",
    desc: "84 条等值差异归并为 1 个可付费根因，重复提交只补充证据，赏金为 0。",
  },
  {
    num: "02",
    title: "同版自审无奖励",
    desc: "同一身份在该版本提交过挑战，自动失去本版复核席位与报酬。",
  },
  {
    num: "03",
    title: "查出缺陷与通过报酬相同",
    desc: "Iris 与 Orion 每人每版 7.5、共 15，查出缺陷与确认通过的审计报酬相同。",
  },
  {
    num: "04",
    title: "分歧冻结与无挑战退款",
    desc: "复算出现分歧即冻结结算，全程无有效挑战时退回 70 赏金。",
  },
];

export const Slide04Incentives: React.FC = () => {
  const frame = useCurrentFrame();

  const pTitle = springProgress(frame, 1);
  const pBar = easeOutCubic(frame, 8, 34);
  const pTable = springProgress(frame, 18);
  const pRules = springProgress(frame, 28);

  return (
    <SlideFrame
      dark={false}
      sectionCode="04 / INCENTIVE MECHANISM"
      sectionLabel="ANTI-SPAM BOUNTY & DUAL-VERSION AUDIT LEDGER"
      rightLabel="BUDGET = 100 SIMULATED POINTS"
      footerLeft="本地演示 · 模拟积分 · 无真实代币。70 / 30 为演示参数，已收证据或审计劳动的版本须完成结算。"
      footerRight="evidence/vsr/receipt.json · rewards.py"
    >
      <div style={{ display: "flex", flexDirection: "column", height: "100%" }}>
        {/* Header */}
        <Reveal progress={pTitle} offsetY={20}>
          <div style={{ marginBottom: 24 }}>
            <h2
              style={{
                margin: 0,
                fontSize: 54,
                fontWeight: 800,
                letterSpacing: "-0.035em",
                lineHeight: 1.12,
                color: COLORS.paperInk,
              }}
            >
              同一根因只奖一次，
              <span style={{ color: COLORS.emerald }}>两轮复核各有报酬</span>
            </h2>
          </div>
        </Reveal>

        {/* Proportional 100-Point Budget Ribbon */}
        <div style={{ marginBottom: 32 }}>
          <div
            style={{
              display: "flex",
              height: 54,
              borderRadius: 10,
              overflow: "hidden",
              gap: 4,
              background: COLORS.paperLine,
            }}
          >
            <div
              style={{
                width: `${70 * pBar}%`,
                background: COLORS.forestBrand,
                color: COLORS.limeBright,
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                padding: "0 24px",
                fontWeight: 800,
                overflow: "hidden",
                whiteSpace: "nowrap",
              }}
            >
              <span style={{ fontSize: 22 }}>挑战赏金 · 仅首个有效根因</span>
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 30,
                  fontVariantNumeric: "tabular-nums",
                }}
              >
                70
              </span>
            </div>

            <div
              style={{
                width: `${15 * pBar}%`,
                background: COLORS.emeraldMid,
                color: COLORS.white,
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                padding: "0 16px",
                fontWeight: 700,
                overflow: "hidden",
                whiteSpace: "nowrap",
              }}
            >
              <span style={{ fontSize: 18 }}>Iris 每版 7.5</span>
              <span style={{ fontFamily: FONTS.mono, fontSize: 26 }}>15</span>
            </div>

            <div
              style={{
                width: `${15 * pBar}%`,
                background: COLORS.limeSoft,
                color: COLORS.forestDeep,
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                padding: "0 16px",
                fontWeight: 800,
                overflow: "hidden",
                whiteSpace: "nowrap",
              }}
            >
              <span style={{ fontSize: 18 }}>Orion 每版 7.5</span>
              <span style={{ fontFamily: FONTS.mono, fontSize: 26 }}>15</span>
            </div>
          </div>
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              marginTop: 10,
              fontSize: 18,
              color: COLORS.paperSub,
              fontFamily: FONTS.mono,
            }}
          >
            <span>v1 结算支付 85（Nova 70 + Iris 7.5 + Orion 7.5），预留 15</span>
            <span>v2 复审通过再付 15（每人每版 7.5，共 15），余额清零</span>
          </div>
        </div>

        {/* Lower Split: Exact VSR Payout Ledger + 4 Anti-Gaming Rules */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1.22fr 0.78fr",
            gap: 56,
            flex: 1,
            alignItems: "start",
          }}
        >
          {/* Left: Clean Editorial Ledger Table */}
          <Reveal progress={pTable} offsetY={22}>
            <div>
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 17,
                  fontWeight: 700,
                  color: COLORS.paperMuted,
                  letterSpacing: "0.08em",
                  marginBottom: 12,
                }}
              >
                VERIFIED ORDER SETTLEMENT · 实测回执账本（余额 0.0）
              </div>
              <table
                style={{
                  width: "100%",
                  borderCollapse: "collapse",
                  textAlign: "left",
                }}
              >
                <thead>
                  <tr
                    style={{
                      borderBottom: `2px solid ${COLORS.forestBrand}`,
                      fontFamily: FONTS.mono,
                      fontSize: 16,
                      color: COLORS.paperMuted,
                    }}
                  >
                    <th style={{ padding: "12px 0", fontWeight: 700 }}>参与角色 / 样本</th>
                    <th style={{ padding: "12px 8px", textAlign: "right", fontWeight: 700 }}>v1</th>
                    <th style={{ padding: "12px 8px", textAlign: "right", fontWeight: 700 }}>v2</th>
                    <th style={{ padding: "12px 8px", textAlign: "right", fontWeight: 700 }}>合计</th>
                    <th style={{ padding: "12px 0 12px 14px", textAlign: "right", fontWeight: 700 }}>
                      建议权重
                    </th>
                  </tr>
                </thead>
                <tbody>
                  {INCENTIVE_LEDGER.rows.map((r, idx) => {
                    const rowP = easeOutCubic(frame, 20 + idx * 5, 36 + idx * 5);
                    const isZero = r.total === 0;
                    const badgeBg =
                      r.status === "first"
                        ? COLORS.limeSoft
                        : r.status === "audit"
                        ? COLORS.paperTagBg
                        : COLORS.terracottaSoft;
                    const badgeInk =
                      r.status === "first"
                        ? COLORS.forestDeep
                        : r.status === "audit"
                        ? COLORS.paperTagInk
                        : COLORS.terracottaDeep;
                    const badgeText =
                      r.status === "first"
                        ? "首个有效"
                        : r.status === "duplicate"
                        ? "同根因归零"
                        : r.status === "rejected"
                        ? "驳回归零"
                        : "每版 7.5";

                    return (
                      <tr
                        key={r.actor}
                        style={{
                          borderBottom: `1px solid ${COLORS.paperBorder}`,
                          opacity: rowP,
                        }}
                      >
                        <td style={{ padding: "16px 0" }}>
                          <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
                            <span
                              style={{
                                fontSize: 24,
                                fontWeight: 800,
                                color: isZero ? COLORS.paperMuted : COLORS.paperInk,
                              }}
                            >
                              {r.actor}
                            </span>
                            <span
                              style={{
                                fontSize: 15,
                                fontWeight: 700,
                                padding: "3px 9px",
                                borderRadius: 5,
                                background: badgeBg,
                                color: badgeInk,
                              }}
                            >
                              {badgeText}
                            </span>
                          </div>
                          <div
                            style={{
                              fontSize: 17,
                              color: COLORS.paperSub,
                              marginTop: 4,
                              fontFamily: FONTS.mono,
                            }}
                          >
                            {r.sample} · {r.role}
                          </div>
                        </td>
                        <td
                          style={{
                            padding: "16px 8px",
                            textAlign: "right",
                            fontFamily: FONTS.mono,
                            fontSize: 22,
                            color: isZero ? COLORS.paperMuted : COLORS.paperInk,
                            fontVariantNumeric: "tabular-nums",
                          }}
                        >
                          {r.v1}
                        </td>
                        <td
                          style={{
                            padding: "16px 8px",
                            textAlign: "right",
                            fontFamily: FONTS.mono,
                            fontSize: 22,
                            color: r.v2 > 0 ? COLORS.emerald : COLORS.paperMuted,
                            fontVariantNumeric: "tabular-nums",
                          }}
                        >
                          {r.v2}
                        </td>
                        <td
                          style={{
                            padding: "16px 8px",
                            textAlign: "right",
                            fontFamily: FONTS.mono,
                            fontSize: 30,
                            fontWeight: 800,
                            color: isZero
                              ? COLORS.terracottaDeep
                              : r.status === "first"
                              ? COLORS.forestBrand
                              : COLORS.emerald,
                            fontVariantNumeric: "tabular-nums",
                          }}
                        >
                          {r.total}
                        </td>
                        <td
                          style={{
                            padding: "16px 0 16px 14px",
                            textAlign: "right",
                            fontFamily: FONTS.mono,
                            fontSize: 20,
                            fontWeight: 700,
                            color: isZero ? COLORS.paperMuted : COLORS.paperInk,
                          }}
                        >
                          {r.weight}
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </Reveal>

          {/* Right: 4 Anti-Gaming Principles */}
          <Reveal progress={pRules} offsetY={22}>
            <div
              style={{
                borderLeft: `1px solid ${COLORS.paperBorder}`,
                paddingLeft: 44,
                display: "flex",
                flexDirection: "column",
                gap: 22,
              }}
            >
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 17,
                  fontWeight: 700,
                  color: COLORS.paperMuted,
                  letterSpacing: "0.08em",
                }}
              >
                ANTI-GAMING INVARIANTS · 四条硬约束
              </div>
              {RULES.map((rule) => (
                <div key={rule.num} style={{ display: "flex", gap: 16 }}>
                  <div
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: 22,
                      fontWeight: 800,
                      color: COLORS.emerald,
                      lineHeight: 1.25,
                      flexShrink: 0,
                    }}
                  >
                    {rule.num}
                  </div>
                  <div>
                    <div
                      style={{
                        fontSize: 24,
                        fontWeight: 800,
                        color: COLORS.paperInk,
                        marginBottom: 4,
                      }}
                    >
                      {rule.title}
                    </div>
                    <div
                      style={{
                        fontSize: 19,
                        lineHeight: 1.48,
                        color: COLORS.paperSub,
                      }}
                    >
                      {rule.desc}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </Reveal>
        </div>
      </div>
    </SlideFrame>
  );
};
