import React from "react";
import { useCurrentFrame } from "remotion";
import { COLORS, FONTS, SlideFrame, springProgress } from "../theme";

export const SLIDE_03_DURATION = 180;

const NEEDS = [
  { en: "AI Infra", zh: "推理优化 · 调度交付", live: true },
  { en: "Math & Reasoning", zh: "数学与逻辑评测", live: true },
  { en: "Retrieval", zh: "搜索与排序质量", live: true },
  { en: "Coding", zh: "代码修复 · 软件工程", live: false },
  { en: "Research", zh: "文献分析 · 实验设计", live: false },
  { en: "Robotics", zh: "机器人控制 · 工业质检", live: false },
  { en: "Finance", zh: "金融分析 · 风控决策", live: false },
  { en: "Personal AI", zh: "旅行规划 · 个人助理", live: false },
  { en: "Long-tail Tasks", zh: "医疗 · 教育 · 垂直行业", live: false },
];

export const Slide03Architecture: React.FC = () => {
  const frame = useCurrentFrame();
  const headP = springProgress(frame, 4);
  const gridP = springProgress(frame, 18);
  const qP = springProgress(frame, 38);

  return (
    <SlideFrame
      dark
      sectionCode="03 / 07"
      sectionLabel="OPPORTUNITY · INFINITE NEEDS, DIVERSE BENCHMARKS"
      rightLabel="LONG-TAIL EVALUATION DEMAND"
      footerLeft="标蓝三项为当前已验证 MVP 案例；其余为长尾生态覆盖方向，需由领域专家开放构建"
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
              fontSize: 64,
              fontWeight: 800,
              letterSpacing: "-0.035em",
              color: COLORS.darkInk,
              lineHeight: 1.06,
            }}
          >
            Infinite AI Needs.{" "}
            <span style={{ color: COLORS.cobalt }}>Diverse Benchmarks.</span>
          </div>
          <div
            style={{
              fontSize: 25,
              color: COLORS.darkSub,
              marginTop: 12,
            }}
          >
            不存在一个超级 Benchmark 满足所有人。不同行业与用户需要大量垂直评测 — 任何专家都可以开发，但市场怎么知道谁可信？
          </div>
        </div>

        {/* 3x3 Long-tail Domain Grid */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(3, 1fr)",
            gap: 18,
            opacity: gridP,
            transform: `translateY(${(1 - gridP) * 14}px)`,
          }}
        >
          {NEEDS.map((n) => (
            <div
              key={n.en}
              style={{
                background: COLORS.darkSurface,
                border: `1px solid ${
                  n.live ? COLORS.cobalt : COLORS.darkBorder
                }`,
                borderLeft: `4px solid ${
                  n.live ? COLORS.cobalt : COLORS.darkBorderStrong
                }`,
                borderRadius: 3,
                padding: "22px 24px",
                display: "flex",
                justifyContent: "space-between",
                alignItems: "center",
              }}
            >
              <div>
                <div
                  style={{
                    fontSize: 27,
                    fontWeight: 800,
                    color: COLORS.darkInk,
                  }}
                >
                  {n.en}
                </div>
                <div
                  style={{
                    fontSize: 18,
                    color: COLORS.darkSub,
                    marginTop: 6,
                  }}
                >
                  {n.zh}
                </div>
              </div>
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 12,
                  fontWeight: 700,
                  padding: "4px 9px",
                  borderRadius: 2,
                  background: n.live ? COLORS.cobaltSoft : COLORS.darkField,
                  color: n.live ? COLORS.cobalt : COLORS.darkMuted,
                }}
              >
                {n.live ? "MVP" : "OPEN"}
              </span>
            </div>
          ))}
        </div>

        {/* Core Question Callout */}
        <div
          style={{
            background: COLORS.darkField,
            border: `1px solid ${COLORS.cobalt}`,
            borderRadius: 3,
            padding: "24px 32px",
            opacity: qP,
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
          }}
        >
          <div
            style={{
              fontSize: 40,
              fontWeight: 800,
              letterSpacing: "-0.025em",
              color: COLORS.darkInk,
            }}
          >
            Who benchmarks the benchmarks?
          </div>
          <div
            style={{
              fontSize: 22,
              color: COLORS.cobalt,
              fontWeight: 700,
            }}
          >
            Benchmark Discovery &amp; Validation →
          </div>
        </div>
      </div>
    </SlideFrame>
  );
};
