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

export const SLIDE_06_DURATION = 70;

const BUYERS = [
  {
    code: "CUSTOMER 01",
    title: "模型选型团队",
    line1: "按版本订购复审，拿到逐条可查的争议样本与快照哈希报告。",
    line2: "通过与否不影响审计费用。",
  },
  {
    code: "CUSTOMER 02",
    title: "评测与榜单维护者",
    line1: "用固定悬赏征集社区反例，把分散误判归并为一次规则修补。",
    line2: "修复后订购 v2 从零复审。",
  },
  {
    code: "CUSTOMER 03",
    title: "按评分发奖的子网",
    line1: "权重分配前订购版本复审，留存签名证据与可撤销社区凭证。",
    line2: "降低规则盲区造成的权重偏移。",
  },
];

const PILOT_STEPS = [
  {
    tag: "PILOT 01",
    label: "同预算对照试点",
    detail: "对比固定内测团队与开放征集，实测每确认根因成本、每小时新增盲区与误认证率。",
    active: true,
  },
  {
    tag: "PILOT 02",
    label: "扩展评测适配器",
    detail: "从精确有理数等价扩展至代码单测与多学科评分规则，验证跨领域归并效果。",
    active: false,
  },
  {
    tag: "PILOT 03",
    label: "开放网络防串谋",
    detail: "探索承诺-揭示（Commit-Reveal）防抢跑与随机分派防串谋，当前不含主网部署或代币发行。",
    active: false,
  },
];

export const Slide06Value: React.FC = () => {
  const frame = useCurrentFrame();

  const pTitle = springProgress(frame, 1);
  const pTrack = easeOutCubic(frame, 26, 54);

  return (
    <SlideFrame
      dark={false}
      sectionCode="06 / BUYERS & NEXT PILOT"
      sectionLabel="WHO PAYS · HOW WE VALIDATE OPEN AUDIT ECONOMICS"
      rightLabel="PROPOSAL.md"
      footerLeft="当前尚未验证真实付费意愿。若试点表明开放征集收益不足，将保留轻量级本地 CI 审计工具。"
      footerRight="PROPOSAL.md · §5–§6"
    >
      <div
        style={{
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          height: "100%",
        }}
      >
        {/* Header */}
        <Reveal progress={pTitle} offsetY={20}>
          <div>
            <h2
              style={{
                margin: 0,
                fontSize: 58,
                fontWeight: 800,
                letterSpacing: "-0.035em",
                lineHeight: 1.12,
                color: COLORS.paperInk,
              }}
            >
              客户买到
              <span style={{ color: COLORS.emerald }}>逐条可查的评分报告</span>
            </h2>
          </div>
        </Reveal>

        {/* Top Half: 3 Crisp Customer Columns */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(3, 1fr)",
            gap: 56,
            marginTop: 20,
          }}
        >
          {BUYERS.map((b, idx) => {
            const p = springProgress(frame, 8 + idx * 6);
            return (
              <Reveal key={b.code} progress={p} offsetY={22}>
                <div
                  style={{
                    borderTop: `4px solid ${
                      idx === 0
                        ? COLORS.forestBrand
                        : idx === 1
                        ? COLORS.emeraldMid
                        : COLORS.limeDark
                    }`,
                    paddingTop: 24,
                    display: "flex",
                    flexDirection: "column",
                    gap: 16,
                  }}
                >
                  <div
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: 17,
                      fontWeight: 800,
                      color: COLORS.emerald,
                      letterSpacing: "0.08em",
                    }}
                  >
                    {b.code}
                  </div>
                  <div
                    style={{
                      fontSize: 34,
                      fontWeight: 800,
                      color: COLORS.paperInk,
                      letterSpacing: "-0.02em",
                    }}
                  >
                    {b.title}
                  </div>
                  <div
                    style={{
                      fontSize: 23,
                      color: COLORS.paperInk,
                      lineHeight: 1.5,
                    }}
                  >
                    {b.line1}
                  </div>
                  <div
                    style={{
                      fontSize: 21,
                      fontWeight: 700,
                      color: COLORS.emerald,
                      lineHeight: 1.45,
                    }}
                  >
                    {b.line2}
                  </div>
                </div>
              </Reveal>
            );
          })}
        </div>

        {/* Bottom Half: Next Pilot Roadmap */}
        <div
          style={{
            borderTop: `1px solid ${COLORS.paperBorder}`,
            paddingTop: 26,
            marginTop: 14,
          }}
        >
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              marginBottom: 18,
            }}
          >
            <span
              style={{
                fontFamily: FONTS.mono,
                fontSize: 18,
                fontWeight: 800,
                color: COLORS.paperMuted,
                letterSpacing: "0.08em",
              }}
            >
              NEXT PILOT · 下一步实测与演进
            </span>
            <span
              style={{
                fontFamily: FONTS.mono,
                fontSize: 17,
                color: COLORS.emerald,
                fontWeight: 700,
              }}
            >
              买方订购版本复审，通过与否不影响费用
            </span>
          </div>

          {/* Horizontal Progress SVG Track */}
          <svg
            width="1752"
            height="28"
            viewBox="0 0 1752 28"
            style={{ display: "block", marginBottom: 18 }}
          >
            <line
              x1="14"
              y1="14"
              x2="1738"
              y2="14"
              stroke={COLORS.paperBorder}
              strokeWidth="3"
            />
            <line
              x1="14"
              y1="14"
              x2={14 + 1724 * pTrack}
              y2="14"
              stroke={COLORS.forestBrand}
              strokeWidth="3.5"
            />
            {[14, 600, 1188].map((cx, idx) => (
              <circle
                key={cx}
                cx={cx}
                cy={14}
                r={idx === 0 ? 10 : 8}
                fill={idx === 0 ? COLORS.lime : COLORS.paperCard}
                stroke={COLORS.forestBrand}
                strokeWidth="3"
              />
            ))}
          </svg>

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(3, 1fr)",
              gap: 56,
            }}
          >
            {PILOT_STEPS.map((ph, idx) => {
              const p = springProgress(frame, 32 + idx * 6);
              return (
                <Reveal key={ph.tag} progress={p} offsetY={16}>
                  <div>
                    <div
                      style={{
                        display: "inline-block",
                        fontFamily: FONTS.mono,
                        fontSize: 16,
                        fontWeight: 800,
                        letterSpacing: "0.07em",
                        padding: "3px 10px",
                        borderRadius: 5,
                        background: ph.active
                          ? COLORS.forestBrand
                          : COLORS.paperTagBg,
                        color: ph.active ? COLORS.limeBright : COLORS.paperTagInk,
                        marginBottom: 10,
                      }}
                    >
                      {ph.tag}
                    </div>
                    <div
                      style={{
                        fontSize: 28,
                        fontWeight: 800,
                        color: COLORS.paperInk,
                        marginBottom: 6,
                      }}
                    >
                      {ph.label}
                    </div>
                    <div
                      style={{
                        fontSize: 21,
                        lineHeight: 1.48,
                        color: COLORS.paperSub,
                      }}
                    >
                      {ph.detail}
                    </div>
                  </div>
                </Reveal>
              );
            })}
          </div>
        </div>
      </div>
    </SlideFrame>
  );
};
