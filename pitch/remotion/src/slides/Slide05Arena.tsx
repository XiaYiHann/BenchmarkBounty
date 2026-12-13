import React from "react";
import { useCurrentFrame } from "remotion";
import { COLORS, FONTS, Reveal, SlideFrame, springProgress } from "../theme";
import { ARENA_ROWS, DEMO_URL, HOLDOUT_RESULT } from "../data";

export const SLIDE_05_DURATION = 68;

const GATES = [
  { metric: "100%", label: "约定范围全量覆盖" },
  { metric: "2 / 2", label: "两名独立审计一致" },
  { metric: "0", label: "严重未解决根因" },
  { metric: "可撤销", label: "绑定当版快照与规则" },
] as const;

export const Slide05Arena: React.FC = () => {
  const frame = useCurrentFrame();
  const pTitle = springProgress(frame, 1);
  const pGates = springProgress(frame, 8);
  const pCols = springProgress(frame, 16);
  const d = HOLDOUT_RESULT;

  return (
    <SlideFrame
      dark
      sectionCode="05 / CERTIFICATION & GENERALIZATION"
      sectionLabel="QUANTITATIVE GATES · QWEN3-8B HOLDOUT · 1,000-PERMUTATION ARENA"
      rightLabel={`LIVE DEMO · ${DEMO_URL}`}
      footerLeft="Qwen3-8B 定向分数集不作跨模型排名；K=12 策略对照各策略本地筛选成本不同，不能证明去中心化优于全扫。"
      footerRight="按 D 打开本机工作台 · 127.0.0.1:8519"
    >
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          height: "100%",
        }}
      >
        <Reveal progress={pTitle} offsetY={14}>
          <h2
            style={{
              margin: 0,
              fontSize: 50,
              fontWeight: 800,
              letterSpacing: "-0.035em",
              lineHeight: 1.12,
              color: COLORS.darkInk,
            }}
          >
            量化发证门禁、独立新题复现与{" "}
            <span style={{ color: COLORS.cobaltLight }}>策略竞争对照</span>
          </h2>
        </Reveal>

        {/* 4 Quantitative Certification Gates */}
        <Reveal progress={pGates} offsetY={12}>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(4, 1fr)", gap: 18 }}>
            {GATES.map((g) => (
              <div
                key={g.label}
                style={{
                  background: COLORS.darkSurface,
                  border: `1px solid ${COLORS.darkBorderStrong}`,
                  borderRadius: 3,
                  padding: "16px 20px",
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "baseline",
                }}
              >
                <span style={{ fontFamily: FONTS.mono, fontSize: 32, fontWeight: 800, color: COLORS.passLight }}>
                  {g.metric}
                </span>
                <span style={{ fontSize: 18, fontWeight: 700, color: COLORS.darkInk }}>
                  {g.label}
                </span>
              </div>
            ))}
          </div>
        </Reveal>

        {/* 2-Column Proof: Left Holdout + Sensitivity | Right 1,000-Perm Strategy Table */}
        <Reveal progress={pCols} offsetY={14}>
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 40, alignItems: "stretch" }}>
            {/* Left: Independent Holdout & Sensitivity */}
            <div
              style={{
                background: COLORS.darkSurface,
                border: `1px solid ${COLORS.darkBorder}`,
                borderTop: `2px solid ${COLORS.darkInk}`,
                borderRadius: 3,
                padding: "24px 28px",
                display: "flex",
                flexDirection: "column",
                justifyContent: "space-between",
                gap: 18,
              }}
            >
              <div>
                <div style={{ fontFamily: FONTS.mono, fontSize: 14, fontWeight: 700, color: COLORS.cobaltLight, marginBottom: 8 }}>
                  INDEPENDENT HOLDOUT · QWEN3-8B ON A100（与 MATH-500 零重合）
                </div>
                <div style={{ fontSize: 24, fontWeight: 800, color: COLORS.darkInk, marginBottom: 14 }}>
                  256 道新分数题 → {d.confirmed} 份可核对 → 仍漏{" "}
                  <span style={{ color: COLORS.passLight }}>+{d.newlyAccepted}</span> 份
                </div>
                <div style={{ display: "grid", gridTemplateColumns: "repeat(3, 1fr)", gap: 12 }}>
                  <div style={{ border: `1px solid ${COLORS.darkBorder}`, padding: "12px 14px", borderRadius: 3 }}>
                    <div style={{ fontSize: 15, color: COLORS.darkMuted }}>字符串匹配</div>
                    <div style={{ fontFamily: FONTS.mono, fontSize: 34, fontWeight: 800, color: COLORS.darkInk }}>
                      {d.lexical}
                    </div>
                  </div>
                  <div style={{ border: `1px solid ${COLORS.darkBorder}`, padding: "12px 14px", borderRadius: 3 }}>
                    <div style={{ fontSize: 15, color: COLORS.darkMuted }}>统一排版命令</div>
                    <div style={{ fontFamily: FONTS.mono, fontSize: 34, fontWeight: 800, color: COLORS.cobaltLight }}>
                      {d.styled} <span style={{ fontSize: 16 }}>+{d.latexStyleDelta}</span>
                    </div>
                  </div>
                  <div style={{ border: `1px solid ${COLORS.passLight}`, padding: "12px 14px", borderRadius: 3 }}>
                    <div style={{ fontSize: 15, color: COLORS.passLight }}>精确数值等价</div>
                    <div style={{ fontFamily: FONTS.mono, fontSize: 34, fontWeight: 800, color: COLORS.passLight }}>
                      {d.exact} <span style={{ fontSize: 16 }}>+{d.decimalFractionDelta}</span>
                    </div>
                  </div>
                </div>
                <div style={{ fontSize: 15.5, color: COLORS.darkMuted, marginTop: 10 }}>
                  77 份达长度上限、3 份超语法排除；双路独立复核 0 分歧（answers.json / holdout.json）。
                </div>
              </div>

              <div style={{ borderTop: `1px dashed ${COLORS.darkBorderStrong}`, paddingTop: 14 }}>
                <div style={{ fontFamily: FONTS.mono, fontSize: 14, color: COLORS.darkMuted, marginBottom: 6 }}>
                  AI INFRA SENSITIVITY · 时限敏感性验证（64 组配对计时）
                </div>
                <div style={{ fontSize: 18, color: COLORS.darkSub, lineHeight: 1.5 }}>
                  3× (6.302s)、4× (8.403s)、5× (10.504s) 三档阈值均出现{" "}
                  <b style={{ color: COLORS.failLight }}>8/8 组胜负反转</b>；
                  最慢完成时刻上界（17.091s）对照回归 <b style={{ color: COLORS.passLight }}>0/8</b>。
                </div>
              </div>
            </div>

            {/* Right: Strategy Comparison & Live Demo */}
            <div
              style={{
                background: COLORS.darkSurface,
                border: `1px solid ${COLORS.darkBorder}`,
                borderTop: `2px solid ${COLORS.darkInk}`,
                borderRadius: 3,
                padding: "24px 28px",
                display: "flex",
                flexDirection: "column",
                justifyContent: "space-between",
              }}
            >
              <div>
                <div style={{ fontFamily: FONTS.mono, fontSize: 14, fontWeight: 700, color: COLORS.cobaltLight, marginBottom: 8 }}>
                  STRATEGY ARENA · 1,000 PERMUTATIONS · K = 12（候选池 1,297）
                </div>
                <div style={{ fontSize: 24, fontWeight: 800, color: COLORS.darkInk, marginBottom: 14 }}>
                  同样提交 12 条，轮转覆盖更广，排版命中更高
                </div>

                <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 18 }}>
                  <thead>
                    <tr style={{ borderBottom: `1.5px solid ${COLORS.darkInk}`, fontFamily: FONTS.mono, fontSize: 14, color: COLORS.darkMuted, textAlign: "left" }}>
                      <th style={{ padding: "8px 0" }}>策略</th>
                      <th style={{ padding: "8px 8px", textAlign: "right" }}>覆盖题数 / 9</th>
                      <th style={{ padding: "8px 0", textAlign: "right" }}>平均确认条数</th>
                    </tr>
                  </thead>
                  <tbody>
                    {ARENA_ROWS.map((r) => (
                      <tr key={r.name} style={{ borderBottom: `1px solid ${COLORS.darkBorder}` }}>
                        <td style={{ padding: "12px 0" }}>
                          <div style={{ fontWeight: 700, color: r.hi ? COLORS.passLight : COLORS.darkInk }}>
                            {r.name}
                          </div>
                          <div style={{ fontSize: 14, color: COLORS.darkMuted }}>{r.tag}</div>
                        </td>
                        <td style={{ padding: "12px 8px", textAlign: "right", fontFamily: FONTS.mono, fontWeight: 800, color: r.hi ? COLORS.passLight : COLORS.darkInk }}>
                          {r.q}
                        </td>
                        <td style={{ padding: "12px 0", textAlign: "right", fontFamily: FONTS.mono, color: COLORS.darkSub }}>
                          {r.rows}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <div
                style={{
                  borderTop: `1px solid ${COLORS.darkBorder}`,
                  paddingTop: 12,
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  fontFamily: FONTS.mono,
                  fontSize: 15,
                }}
              >
                <span style={{ color: COLORS.cobaltLight, fontWeight: 700 }}>
                  按 D 打开交互式评测广场与悬赏认领
                </span>
                <span style={{ color: COLORS.darkMuted }}>{DEMO_URL}</span>
              </div>
            </div>
          </div>
        </Reveal>
      </div>
    </SlideFrame>
  );
};
