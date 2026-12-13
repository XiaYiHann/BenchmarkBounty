import React from "react";
import { useCurrentFrame } from "remotion";
import { COLORS, FONTS, Reveal, SlideFrame, springProgress } from "../theme";
import { INFRA_CASE, VSR_CASE } from "../data";

export const SLIDE_02_DURATION = 68;

export const Slide02Archive: React.FC = () => {
  const frame = useCurrentFrame();
  const pTitle = springProgress(frame, 1);
  const pLeft = springProgress(frame, 8);
  const pRight = springProgress(frame, 16);

  return (
    <SlideFrame
      dark={false}
      sectionCode="02 / EMPIRICAL CASES"
      sectionLabel="TWO REAL AUDITS · AI INFRA SCHEDULER REVERSAL & MATH-500 EQUIVALENCE"
      rightLabel="evidence/infra/ · evidence/vsr/"
      footerLeft="AI Infra 为受控 A100 调度压测，VSR 原档标注字符串为初筛；两例均验证评分口径缺陷，不指控模型蓄意作弊。"
      footerRight="8/8 负载组反转 · 84 条等值改判"
    >
      <div style={{ display: "flex", flexDirection: "column", height: "100%" }}>
        <Reveal progress={pTitle} offsetY={14}>
          <div style={{ marginBottom: 28 }}>
            <h2
              style={{
                margin: 0,
                fontSize: 52,
                fontWeight: 800,
                letterSpacing: "-0.035em",
                lineHeight: 1.12,
                color: COLORS.paperInk,
              }}
            >
              同一模型与输出，评分规则一错，
              <span style={{ color: COLORS.cobalt }}>胜负与分数全反</span>
            </h2>
          </div>
        </Reveal>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr",
            gap: 44,
            flex: 1,
            alignItems: "stretch",
          }}
        >
          {/* Left: Case A — AI Infra */}
          <Reveal progress={pLeft} offsetY={16}>
            <div
              style={{
                height: "100%",
                background: COLORS.paperCard,
                border: `1px solid ${COLORS.paperBorderStrong}`,
                borderTop: `3px solid ${COLORS.paperInk}`,
                borderRadius: 3,
                padding: "28px 32px",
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
                    fontFamily: FONTS.mono,
                    fontSize: 15,
                    fontWeight: 700,
                    color: COLORS.paperMuted,
                    marginBottom: 10,
                  }}
                >
                  <span>CASE A · AI INFRA (A100 QWEN3-8B)</span>
                  <span style={{ color: COLORS.cobalt }}>128 SIGNED ROWS</span>
                </div>
                <div
                  style={{
                    fontSize: 34,
                    fontWeight: 800,
                    color: COLORS.paperInk,
                    marginBottom: 10,
                  }}
                >
                  先开口，还是按时交付？
                </div>
                <div style={{ fontSize: 20, color: COLORS.paperSub, lineHeight: 1.5 }}>
                  同一批 {INFRA_CASE.pairedInputs} 输入、32-token 哈希 100% 一致；合同要求在{" "}
                  <b style={{ fontFamily: FONTS.mono, color: COLORS.paperInk }}>
                    {INFRA_CASE.deadlineSec}
                  </b>{" "}
                  内交付完整 32 token（4× 中位数）。
                </div>
              </div>

              <table
                style={{
                  width: "100%",
                  borderCollapse: "collapse",
                  margin: "18px 0",
                  fontSize: 20,
                }}
              >
                <thead>
                  <tr
                    style={{
                      borderBottom: `2px solid ${COLORS.paperInk}`,
                      fontFamily: FONTS.mono,
                      fontSize: 15,
                      color: COLORS.paperMuted,
                      textAlign: "left",
                    }}
                  >
                    <th style={{ padding: "10px 0" }}>评分口径</th>
                    <th style={{ padding: "10px 8px", textAlign: "right" }}>轮转调度</th>
                    <th style={{ padding: "10px 8px", textAlign: "right" }}>串行调度</th>
                    <th style={{ padding: "10px 0", textAlign: "right" }}>判胜</th>
                  </tr>
                </thead>
                <tbody>
                  <tr style={{ borderBottom: `1px solid ${COLORS.paperBorder}` }}>
                    <td style={{ padding: "16px 0", fontWeight: 700 }}>v1 · 只看首 Token</td>
                    <td style={{ padding: "16px 8px", textAlign: "right", fontFamily: FONTS.mono, fontWeight: 700 }}>
                      64 / 64
                    </td>
                    <td style={{ padding: "16px 8px", textAlign: "right", fontFamily: FONTS.mono }}>
                      32 / 64
                    </td>
                    <td style={{ padding: "16px 0", textAlign: "right", fontWeight: 800, color: COLORS.fail }}>
                      轮转胜
                    </td>
                  </tr>
                  <tr style={{ borderBottom: `1px solid ${COLORS.paperBorder}`, background: COLORS.passSoft }}>
                    <td style={{ padding: "16px 0", fontWeight: 800, color: COLORS.pass }}>
                      v2 · 交满 32 Token
                    </td>
                    <td style={{ padding: "16px 8px", textAlign: "right", fontFamily: FONTS.mono, color: COLORS.fail, fontWeight: 700 }}>
                      0 / 64
                    </td>
                    <td style={{ padding: "16px 8px", textAlign: "right", fontFamily: FONTS.mono, color: COLORS.pass, fontWeight: 800 }}>
                      31 / 64
                    </td>
                    <td style={{ padding: "16px 0", textAlign: "right", fontWeight: 800, color: COLORS.pass }}>
                      串行胜
                    </td>
                  </tr>
                </tbody>
              </table>

              <div
                style={{
                  borderTop: `1px solid ${COLORS.paperBorder}`,
                  paddingTop: 14,
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "baseline",
                }}
              >
                <span style={{ fontSize: 19, color: COLORS.paperSub }}>
                  共 <b style={{ color: COLORS.paperInk }}>65 条改判</b>，归并 1 个根因（{INFRA_CASE.netuid}）
                </span>
                <span style={{ fontFamily: FONTS.mono, fontSize: 28, fontWeight: 800, color: COLORS.fail }}>
                  {INFRA_CASE.reversedGroups} 组反转
                </span>
              </div>
            </div>
          </Reveal>

          {/* Right: Case B — MATH-500 */}
          <Reveal progress={pRight} offsetY={16}>
            <div
              style={{
                height: "100%",
                background: COLORS.paperCard,
                border: `1px solid ${COLORS.paperBorderStrong}`,
                borderTop: `3px solid ${COLORS.paperInk}`,
                borderRadius: 3,
                padding: "28px 32px",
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
                    fontFamily: FONTS.mono,
                    fontSize: 15,
                    fontWeight: 700,
                    color: COLORS.paperMuted,
                    marginBottom: 10,
                  }}
                >
                  <span>CASE B · MATH-500 (QWEN2.5-7B)</span>
                  <span style={{ color: COLORS.cobalt }}>5,709 IN-SCOPE ROWS</span>
                </div>
                <div
                  style={{
                    fontSize: 34,
                    fontWeight: 800,
                    color: COLORS.paperInk,
                    marginBottom: 10,
                  }}
                >
                  一字之差，16 次答对全判零分
                </div>
                <div style={{ fontSize: 20, color: COLORS.paperSub, lineHeight: 1.5 }}>
                  题 M266「1–100 选 3 的倍数概率」：模型 16 次全答 33/100，仅因参考答案多一个排版字母{" "}
                  <b style={{ fontFamily: FONTS.mono, color: COLORS.fail }}>d</b> 被判 0/16。
                </div>
              </div>

              {/* Clean Diff Strip */}
              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "1fr 1fr",
                  gap: 16,
                  margin: "16px 0",
                }}
              >
                <div
                  style={{
                    background: COLORS.paperBg,
                    border: `1px solid ${COLORS.paperBorder}`,
                    borderRadius: 3,
                    padding: "16px 18px",
                  }}
                >
                  <div style={{ fontFamily: FONTS.mono, fontSize: 14, color: COLORS.paperMuted, marginBottom: 6 }}>
                    MODEL · 16/16 IDENTICAL
                  </div>
                  <div style={{ fontFamily: FONTS.mono, fontSize: 28, fontWeight: 800, color: COLORS.paperInk }}>
                    \frac{"{33}{100}"}
                  </div>
                </div>
                <div
                  style={{
                    background: COLORS.failSoft,
                    border: `1px solid ${COLORS.fail}`,
                    borderRadius: 3,
                    padding: "16px 18px",
                  }}
                >
                  <div style={{ fontFamily: FONTS.mono, fontSize: 14, color: COLORS.fail, fontWeight: 700, marginBottom: 6 }}>
                    GOLD · 字符串初筛 0/16 → 复核 16/16
                  </div>
                  <div style={{ fontFamily: FONTS.mono, fontSize: 28, fontWeight: 800, color: COLORS.paperInk }}>
                    \<span style={{ background: COLORS.fail, color: COLORS.paperCard, padding: "0 4px" }}>d</span>frac{"{33}{100}"}
                  </div>
                </div>
              </div>

              {/* Funnel Metrics */}
              <div
                style={{
                  display: "grid",
                  gridTemplateColumns: "1fr 1fr",
                  gap: 16,
                  borderTop: `1px solid ${COLORS.paperBorder}`,
                  paddingTop: 14,
                }}
              >
                <div>
                  <div style={{ fontFamily: FONTS.mono, fontSize: 14, color: COLORS.paperMuted }}>
                    5,709 条可复核给分率
                  </div>
                  <div style={{ fontFamily: FONTS.mono, fontSize: 30, fontWeight: 800, color: COLORS.pass }}>
                    {VSR_CASE.lexicalPct} → {VSR_CASE.exactPct}
                  </div>
                </div>
                <div style={{ textAlign: "right" }}>
                  <div style={{ fontFamily: FONTS.mono, fontSize: 14, color: COLORS.paperMuted }}>
                    改判明细（9 题 · 1 根因）
                  </div>
                  <div style={{ fontSize: 19, fontWeight: 700, color: COLORS.paperInk, marginTop: 6 }}>
                    84 条（{VSR_CASE.forms}）
                  </div>
                </div>
              </div>
            </div>
          </Reveal>
        </div>
      </div>
    </SlideFrame>
  );
};
