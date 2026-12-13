import React from "react";
import { useCurrentFrame } from "remotion";
import { COLORS, FONTS, SlideFrame, springProgress } from "../theme";

export const SLIDE_06_DURATION = 180;

const MVP_KPI = [
  {
    value: "65",
    label: "AI Infra 判定变化",
    sub: "8/8 组胜负反转（A100 Qwen3-8B）",
  },
  {
    value: "5,709",
    label: "真实模型回答",
    sub: "MATH-500 公开可核对样本",
  },
  {
    value: "84 → 0",
    label: "已知判定差异",
    sub: "限定数值评分范围内差异清零",
  },
  {
    value: "4 + 1",
    label: "Miner + Validator",
    sub: "多进程 SR25519 HTTP + 本地开发链",
  },
];

const DEVNET_ROWS = [
  {
    task: "AI Infra · inference-deadline",
    net: "NetUID 4 · 链 B",
    block: "#4243",
    split: "35% / 35% / 15% / 15%",
    evidence: "128 签核行 · 65→0",
  },
  {
    task: "MATH-500 · vsr-math500",
    net: "NetUID 6 · 链 A",
    block: "#4704",
    split: "70% / 0% / 15% / 15%",
    evidence: "5,709 可核对 · 84→0",
  },
  {
    task: "Retrieval · retrieval-at-2",
    net: "NetUID 3 · 链 B",
    block: "#752",
    split: "35% / 35% / 15% / 15%",
    evidence: "双根因适配 · 4→0",
  },
];

export const Slide06Value: React.FC = () => {
  const frame = useCurrentFrame();
  const headP = springProgress(frame, 4);
  const kpiP = springProgress(frame, 18);
  const tableP = springProgress(frame, 36);

  return (
    <SlideFrame
      dark
      sectionCode="06 / 07"
      sectionLabel="WORKING MVP · REAL EVIDENCE & DEVNET DEMO"
      rightLabel="132/132 TESTS · LIVE AT 127.0.0.1:8519"
      footerLeft="严谨边界：本地单验证者开发链与两名本地复核进程为机制原型（非独立社区共识，不含真实 TAO 转账）"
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
            Working MVP: From Evidence to Certification
          </div>
          <div
            style={{
              fontSize: 24,
              color: COLORS.darkSub,
              marginTop: 10,
            }}
          >
            已完成从缺陷发现、证据验证、修复复审、奖励分配到版本认证的最小技术闭环，支持现场离线复验。
          </div>
        </div>

        {/* 4 Big KPI Cards */}
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(4, 1fr)",
            gap: 18,
            opacity: kpiP,
            transform: `translateY(${(1 - kpiP) * 14}px)`,
          }}
        >
          {MVP_KPI.map((k) => (
            <div
              key={k.label}
              style={{
                background: COLORS.darkSurface,
                border: `1px solid ${COLORS.darkBorder}`,
                borderTop: `3px solid ${COLORS.cobalt}`,
                borderRadius: 3,
                padding: "24px 22px",
              }}
            >
              <div
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 52,
                  fontWeight: 800,
                  color: COLORS.darkInk,
                  letterSpacing: "-0.03em",
                  lineHeight: 1,
                }}
              >
                {k.value}
              </div>
              <div
                style={{
                  fontSize: 21,
                  fontWeight: 700,
                  color: COLORS.cobalt,
                  marginTop: 12,
                }}
              >
                {k.label}
              </div>
              <div
                style={{
                  fontSize: 16,
                  color: COLORS.darkSub,
                  marginTop: 6,
                  lineHeight: 1.4,
                }}
              >
                {k.sub}
              </div>
            </div>
          ))}
        </div>

        {/* Devnet Yuma Readback Table */}
        <div
          style={{
            background: COLORS.darkSurface,
            border: `1px solid ${COLORS.darkBorder}`,
            borderRadius: 3,
            padding: "22px 28px",
            opacity: tableP,
          }}
        >
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              marginBottom: 14,
            }}
          >
            <span
              style={{
                fontFamily: FONTS.mono,
                fontSize: 14,
                fontWeight: 700,
                color: COLORS.cobalt,
                letterSpacing: "0.08em",
              }}
            >
              LOCAL SUBTENSOR DEVNET · YUMA CONSENSUS READBACK
            </span>
            <span
              style={{
                fontFamily: FONTS.mono,
                fontSize: 14,
                color: COLORS.pass,
                fontWeight: 700,
              }}
            >
              python -m subnet --verify · OFFLINE REPRODUCIBLE
            </span>
          </div>

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "1.35fr 0.85fr 0.55fr 1.15fr 1.1fr",
              padding: "10px 0",
              borderBottom: `1px solid ${COLORS.darkBorderStrong}`,
              fontFamily: FONTS.mono,
              fontSize: 14,
              color: COLORS.darkMuted,
              fontWeight: 700,
            }}
          >
            <span>任务适配器</span>
            <span>开发链 NetUID</span>
            <span>Yuma 块</span>
            <span>矿工侧归一激励</span>
            <span style={{ textAlign: "right" }}>证据结果</span>
          </div>

          {DEVNET_ROWS.map((r, i) => (
            <div
              key={r.task}
              style={{
                display: "grid",
                gridTemplateColumns: "1.35fr 0.85fr 0.55fr 1.15fr 1.1fr",
                padding: "16px 0",
                borderBottom:
                  i < DEVNET_ROWS.length - 1
                    ? `1px solid ${COLORS.darkBorder}`
                    : "none",
                alignItems: "center",
                fontFamily: FONTS.mono,
                fontSize: 18,
              }}
            >
              <span style={{ color: COLORS.darkInk, fontWeight: 700 }}>
                {r.task}
              </span>
              <span style={{ color: COLORS.cobalt, fontWeight: 700 }}>
                {r.net}
              </span>
              <span style={{ color: COLORS.darkSub }}>{r.block}</span>
              <span style={{ color: COLORS.pass, fontWeight: 700 }}>
                {r.split}
              </span>
              <span style={{ textAlign: "right", color: COLORS.darkSub }}>
                {r.evidence}
              </span>
            </div>
          ))}
        </div>
      </div>
    </SlideFrame>
  );
};
