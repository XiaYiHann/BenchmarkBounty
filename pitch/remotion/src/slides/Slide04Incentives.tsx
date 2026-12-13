import React from "react";
import { useCurrentFrame } from "remotion";
import { COLORS, FONTS, Reveal, SlideFrame, springProgress } from "../theme";

export const SLIDE_04_DURATION = 68;

const RULES = [
  {
    num: "01",
    title: "同根因不重奖，多根因 / 同位平分",
    desc: "MATH-500 84 条归并 1 根因只付一次 70；AI Infra 同位命中与 Retrieval 双根因均平分为 35 / 35。",
  },
  {
    num: "02",
    title: "查出缺陷与复核通过同价",
    desc: "两名独立复核者每版各 7.5（两版共 15），彻底消除「乱报缺陷」或「放水过审」偏向。",
  },
  {
    num: "03",
    title: "同版禁自审 + 挑战层承诺揭示",
    desc: "抑制抄袭抢跑与自我背书；无效申诉占掉 1/3 配额且得 0，防垃圾提交。",
  },
  {
    num: "04",
    title: "分歧即冻结，无挑战退还赏金",
    desc: "双路复核分歧立刻冻结结算；全程无有效挑战退还 70 积分，恒满足 预算 = 已付 + 已退 + 余额。",
  },
] as const;

export const Slide04Incentives: React.FC = () => {
  const frame = useCurrentFrame();
  const pTitle = springProgress(frame, 1);
  const pLoop = springProgress(frame, 8);
  const pBody = springProgress(frame, 18);

  return (
    <SlideFrame
      dark={false}
      sectionCode="04 / INCENTIVE MECHANISM"
      sectionLabel="INHERITING LIUM (MARKET) · AFFINE (CUMULATIVE LOOP) · VANTA (PROOF)"
      rightLabel="100 SIMULATED POINTS"
      footerLeft="70 / 30 为首版机制参数（尚未做博弈均衡证明）；单机独立进程与密钥尚不解决现实世界女巫攻击。"
      footerRight="rewards.py · subnet/market.py"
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
          <div>
            <h2
              style={{
                margin: 0,
                fontSize: 50,
                fontWeight: 800,
                letterSpacing: "-0.035em",
                lineHeight: 1.12,
                color: COLORS.paperInk,
              }}
            >
              继承 Affine 式累积改进：
              <span style={{ color: COLORS.cobalt }}>去重悬赏 + 双审同价</span>
            </h2>
          </div>
        </Reveal>

        {/* Affine vs Benchmark Bounty Cumulative Loop Comparison */}
        <Reveal progress={pLoop} offsetY={14}>
          <div
            style={{
              background: COLORS.paperCard,
              border: `1px solid ${COLORS.paperBorderStrong}`,
              borderTop: `2px solid ${COLORS.paperInk}`,
              borderRadius: 3,
              padding: "18px 24px",
              display: "grid",
              gridTemplateColumns: "220px 1fr",
              gap: 16,
              alignItems: "center",
            }}
          >
            <div style={{ fontFamily: FONTS.mono, fontSize: 15, fontWeight: 800, color: COLORS.paperMuted }}>
              CUMULATIVE ENGINE
              <div style={{ fontSize: 17, color: COLORS.paperInk, marginTop: 4 }}>技术母体对标</div>
            </div>
            <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 12, fontFamily: FONTS.mono, fontSize: 17, color: COLORS.paperSub }}>
                <span style={{ width: 170, fontWeight: 700, color: COLORS.paperMuted }}>Affine (SN120)</span>
                <span>Model v1 → Miner 发现训练改进 → Validator 验证改善 → 接受更新 → Model v2</span>
              </div>
              <div
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 12,
                  fontFamily: FONTS.mono,
                  fontSize: 18,
                  fontWeight: 700,
                  color: COLORS.paperInk,
                  borderTop: `1px dashed ${COLORS.paperBorder}`,
                  paddingTop: 10,
                }}
              >
                <span style={{ width: 170, color: COLORS.cobalt }}>Benchmark Bounty</span>
                <span>Benchmark v1 → Miner 发现评测缺陷 → Validator 独立复现 → 修复重审 → Benchmark v2</span>
              </div>
            </div>
          </div>
        </Reveal>

        {/* Lower Split: 100-Point Ribbon + Table | 4 Anti-Gaming Invariants */}
        <Reveal progress={pBody} offsetY={14}>
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "1.12fr 0.88fr",
              gap: 44,
              alignItems: "start",
            }}
          >
            <div>
              <div style={{ fontFamily: FONTS.mono, fontSize: 15, fontWeight: 800, color: COLORS.paperMuted, marginBottom: 10 }}>
                100-POINT ESCROW SPLIT · 初审 85 + 复审 15（买方积分与链上排放独立记账）
              </div>
              {/* Crisp Ink & Mineral Ribbon */}
              <div
                style={{
                  display: "flex",
                  height: 46,
                  borderRadius: 3,
                  overflow: "hidden",
                  border: `1px solid ${COLORS.paperInk}`,
                  marginBottom: 16,
                  fontFamily: FONTS.mono,
                  fontWeight: 800,
                  fontSize: 18,
                }}
              >
                <div style={{ width: "70%", background: COLORS.inkAction, color: COLORS.inkActionFg, display: "flex", alignItems: "center", justifyContent: "space-between", padding: "0 18px" }}>
                  <span>新根因发现赏金（单根因 70 / 双根因 35+35）</span>
                  <span>70</span>
                </div>
                <div style={{ width: "15%", background: COLORS.pass, color: COLORS.paperCard, display: "flex", alignItems: "center", justifyContent: "center" }}>
                  Iris 15
                </div>
                <div style={{ width: "15%", background: COLORS.paperMuted, color: COLORS.paperCard, display: "flex", alignItems: "center", justifyContent: "center" }}>
                  Orion 15
                </div>
              </div>

              <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 19 }}>
                <thead>
                  <tr style={{ borderBottom: `2px solid ${COLORS.paperInk}`, fontFamily: FONTS.mono, fontSize: 14, color: COLORS.paperMuted, textAlign: "left" }}>
                    <th style={{ padding: "10px 0" }}>角色 / 贡献</th>
                    <th style={{ padding: "10px 8px", textAlign: "right" }}>MATH-500</th>
                    <th style={{ padding: "10px 8px", textAlign: "right" }}>AI Infra / 检索</th>
                    <th style={{ padding: "10px 0", textAlign: "right" }}>说明</th>
                  </tr>
                </thead>
                <tbody>
                  <tr style={{ borderBottom: `1px solid ${COLORS.paperBorder}` }}>
                    <td style={{ padding: "13px 0", fontWeight: 700 }}>挑战矿工 1 (Nova)</td>
                    <td style={{ padding: "13px 8px", textAlign: "right", fontFamily: FONTS.mono, fontWeight: 800 }}>70</td>
                    <td style={{ padding: "13px 8px", textAlign: "right", fontFamily: FONTS.mono, fontWeight: 800, color: COLORS.cobalt }}>35</td>
                    <td style={{ padding: "13px 0", textAlign: "right", color: COLORS.paperSub, fontSize: 16 }}>首发现 / 同位平分</td>
                  </tr>
                  <tr style={{ borderBottom: `1px solid ${COLORS.paperBorder}` }}>
                    <td style={{ padding: "13px 0", fontWeight: 700 }}>挑战矿工 2 (Atlas)</td>
                    <td style={{ padding: "13px 8px", textAlign: "right", fontFamily: FONTS.mono, color: COLORS.fail }}>0</td>
                    <td style={{ padding: "13px 8px", textAlign: "right", fontFamily: FONTS.mono, fontWeight: 800, color: COLORS.cobalt }}>35</td>
                    <td style={{ padding: "13px 0", textAlign: "right", color: COLORS.paperSub, fontSize: 16 }}>重复归零 / 独立根因</td>
                  </tr>
                  <tr style={{ borderBottom: `1px solid ${COLORS.paperBorder}` }}>
                    <td style={{ padding: "13px 0", fontWeight: 700 }}>独立复核者 1 (Iris)</td>
                    <td style={{ padding: "13px 8px", textAlign: "right", fontFamily: FONTS.mono, color: COLORS.pass, fontWeight: 700 }}>15</td>
                    <td style={{ padding: "13px 8px", textAlign: "right", fontFamily: FONTS.mono, color: COLORS.pass, fontWeight: 700 }}>15</td>
                    <td style={{ padding: "13px 0", textAlign: "right", color: COLORS.paperSub, fontSize: 16 }}>v1 7.5 + v2 7.5</td>
                  </tr>
                  <tr style={{ borderBottom: `1px solid ${COLORS.paperBorder}` }}>
                    <td style={{ padding: "13px 0", fontWeight: 700 }}>独立复核者 2 (Orion)</td>
                    <td style={{ padding: "13px 8px", textAlign: "right", fontFamily: FONTS.mono, color: COLORS.pass, fontWeight: 700 }}>15</td>
                    <td style={{ padding: "13px 8px", textAlign: "right", fontFamily: FONTS.mono, color: COLORS.pass, fontWeight: 700 }}>15</td>
                    <td style={{ padding: "13px 0", textAlign: "right", color: COLORS.paperSub, fontSize: 16 }}>查错与通过同价</td>
                  </tr>
                </tbody>
              </table>
            </div>

            <div
              style={{
                borderLeft: `1px solid ${COLORS.paperBorderStrong}`,
                paddingLeft: 38,
                display: "flex",
                flexDirection: "column",
                gap: 18,
              }}
            >
              <div style={{ fontFamily: FONTS.mono, fontSize: 15, fontWeight: 800, color: COLORS.paperMuted }}>
                ANTI-GAMING INVARIANTS · 四条硬约束
              </div>
              {RULES.map((r) => (
                <div key={r.num} style={{ display: "flex", gap: 14 }}>
                  <span style={{ fontFamily: FONTS.mono, fontSize: 19, fontWeight: 800, color: COLORS.cobalt }}>
                    {r.num}
                  </span>
                  <div>
                    <div style={{ fontSize: 21, fontWeight: 800, color: COLORS.paperInk, marginBottom: 3 }}>
                      {r.title}
                    </div>
                    <div style={{ fontSize: 17.5, color: COLORS.paperSub, lineHeight: 1.45 }}>
                      {r.desc}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </Reveal>
      </div>
    </SlideFrame>
  );
};
