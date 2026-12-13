import React from "react";
import { useCurrentFrame } from "remotion";
import { COLORS, FONTS, SlideFrame, springProgress } from "../theme";

export const SLIDE_05_DURATION = 180;

const SPLIT = [
  {
    value: "70",
    unit: "PTS",
    title: "缺陷发现赏金",
    color: COLORS.cobalt,
    desc: "按唯一新根因计奖。MATH-500 84 条同源差异仅付 1 笔，重复/无效挑战均 0 分且占名额。",
  },
  {
    value: "15",
    unit: "PTS",
    title: "独立审计 A（Iris）",
    color: COLORS.pass,
    desc: "v1 与 v2 两版全量复核，每版 7.5 分。查出缺陷与确认通过同价，消除“偏袒通过”动机。",
  },
  {
    value: "15",
    unit: "PTS",
    title: "独立审计 B（Orion）",
    color: COLORS.pass,
    desc: "第二独立身份全量复核。两审计意见分歧则冻结整轮结算与发证，禁止同版自审。",
  },
];

export const Slide05Arena: React.FC = () => {
  const frame = useCurrentFrame();
  const headP = springProgress(frame, 4);
  const cardsP = springProgress(frame, 18);
  const rulesP = springProgress(frame, 40);

  return (
    <SlideFrame
      dark
      sectionCode="05 / 07"
      sectionLabel="INCENTIVES · 70 / 30 SIMULATED ESCROW"
      rightLabel="ROOT-CAUSE DEDUP · COMMIT-REVEAL"
      footerLeft="70/30 为当前 MVP 模拟积分参数（非均衡证明）；客户模拟积分与开发链 Yuma 排放独立记账，不含真实 TAO"
      footerRight="EthanXIA"
    >
      <div
        style={{
          flex: 1,
          display: "flex",
          flexDirection: "column",
          justifyContent: "space-between",
          paddingTop: 10,
        }}
      >
        <div
          style={{
            opacity: headP,
            transform: `translateY(${(1 - headP) * 14}px)`,
          }}
        >
          <div
            style={{
              fontSize: 60,
              fontWeight: 800,
              letterSpacing: "-0.03em",
              color: COLORS.darkInk,
              lineHeight: 1.08,
            }}
          >
            Reward verified contributions.
          </div>
          <div
            style={{
              fontSize: 24,
              color: COLORS.darkSub,
              marginTop: 10,
            }}
          >
            单笔 100 模拟积分托管：缺陷发现与双人全量复核分池激励，按可验证贡献结算，无有效缺陷则退还 70 赏金。
          </div>
        </div>

        {/* 3 Big Number Cards */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(3, 1fr)",
            gap: 24,
            opacity: cardsP,
            transform: `translateY(${(1 - cardsP) * 14}px)`,
          }}
        >
          {SPLIT.map((item) => (
            <div
              key={item.title}
              style={{
                background: COLORS.darkSurface,
                border: `1px solid ${COLORS.darkBorder}`,
                borderTop: `4px solid ${item.color}`,
                borderRadius: 3,
                padding: "32px 30px",
                display: "flex",
                flexDirection: "column",
                justifyContent: "space-between",
                minHeight: 330,
              }}
            >
              <div>
                <div
                  style={{
                    display: "flex",
                    alignItems: "baseline",
                    gap: 10,
                  }}
                >
                  <span
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: 96,
                      fontWeight: 800,
                      lineHeight: 0.95,
                      letterSpacing: "-0.04em",
                      color: item.color,
                    }}
                  >
                    {item.value}
                  </span>
                  <span
                    style={{
                      fontFamily: FONTS.mono,
                      fontSize: 20,
                      fontWeight: 700,
                      color: COLORS.darkMuted,
                    }}
                  >
                    {item.unit}
                  </span>
                </div>

                <div
                  style={{
                    fontSize: 28,
                    fontWeight: 700,
                    color: COLORS.darkInk,
                    marginTop: 18,
                  }}
                >
                  {item.title}
                </div>
              </div>

              <div
                style={{
                  fontSize: 19,
                  color: COLORS.darkSub,
                  lineHeight: 1.55,
                  marginTop: 16,
                  paddingTop: 16,
                  borderTop: `1px solid ${COLORS.darkBorder}`,
                }}
              >
                {item.desc}
              </div>
            </div>
          ))}
        </div>

        {/* Bottom 2-column: Anti-gaming + Continuous Demand */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "1fr 1fr",
            gap: 24,
            opacity: rulesP,
          }}
        >
          <div
            style={{
              background: COLORS.darkField,
              border: `1px solid ${COLORS.darkBorder}`,
              borderRadius: 3,
              padding: "22px 26px",
            }}
          >
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 14,
                fontWeight: 700,
                color: COLORS.cobalt,
                letterSpacing: "0.08em",
              }}
            >
              ANTI-GAMING & DEDUP GUARDS
            </div>
            <div
              style={{
                fontSize: 20,
                color: COLORS.darkInk,
                marginTop: 10,
                lineHeight: 1.55,
              }}
            >
              先交哈希再揭示（Commit-Reveal 防抄袭）· 每人每版限 3 条挑战 · 同根因同位平分（如 AI Infra 35 / 35）· 禁止按条数刷分。
            </div>
          </div>

          <div
            style={{
              background: COLORS.darkField,
              border: `1px solid ${COLORS.darkBorder}`,
              borderRadius: 3,
              padding: "22px 26px",
            }}
          >
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 14,
                fontWeight: 700,
                color: COLORS.pass,
                letterSpacing: "0.08em",
              }}
            >
              WHY TASKS & BUDGETS KEEP FLOWING
            </div>
            <div
              style={{
                fontSize: 20,
                color: COLORS.darkInk,
                marginTop: 10,
                lineHeight: 1.55,
              }}
            >
              持续任务来自四类触发：新垂直 Benchmark 发布、v1→v2 规则迭代、新模型上线复审、以及高价值评测的周期性抽查。
            </div>
          </div>
        </div>
      </div>
    </SlideFrame>
  );
};
