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

export const SLIDE_03_DURATION = 74;

const STAGES = [
  {
    step: "01",
    role: "PUBLISHER",
    title: "冻结发布",
    bullets: [
      "锁定题库快照与评分器 v1",
      "公开冻结预算（100 模拟积分）",
      "生成 SHA-256 commitment",
    ],
    accent: COLORS.forestSub,
  },
  {
    step: "02",
    role: "CHALLENGERS",
    title: "签名举证",
    bullets: [
      "Bittensor SDK 本地真实签名",
      "SR25519 绑定订单、版本与题号",
      "每版每人上限 3 条反例",
    ],
    accent: COLORS.lime,
  },
  {
    step: "03",
    role: "VALIDATOR",
    title: "重算与冻结",
    bullets: [
      "验签并独立重算全量样本",
      "按同一评分根因归并去重",
      "发现复算分歧立即冻结结算",
    ],
    accent: COLORS.limeBright,
  },
  {
    step: "04",
    role: "VERIFIERS ×2",
    title: "双路独立复核",
    bullets: [
      "两名不同身份全量复核",
      "交叉相乘 + Math-Verify 0.9.0",
      "举报者严禁在同版本自审",
    ],
    accent: COLORS.limeSoft,
  },
  {
    step: "05",
    role: "COMMUNITY CERT",
    title: "社区认证凭证",
    bullets: [
      "条件：覆盖 100%、双人独立通过、未解根因 0",
      "凭证仅绑定当版快照与范围，v2 须从零复审",
      "独立性失效或现重大偏差时凭证可撤销",
    ],
    accent: COLORS.limeBright,
  },
];

export const Slide03Architecture: React.FC = () => {
  const frame = useCurrentFrame();

  const pTitle = springProgress(frame, 1);
  const pRail = easeOutCubic(frame, 10, 48);
  const pLoop = easeOutCubic(frame, 42, 62);
  const pBottom = springProgress(frame, 50);

  return (
    <SlideFrame
      dark
      sectionCode="03 / SUBNET ARCHITECTURE"
      sectionLabel="END-TO-END AUDIT PROTOCOL · LOCAL SIGNED LEDGER"
      rightLabel="SR25519 · SQLITE · REVOCABLE CERT"
      footerLeft="先锁定快照与判定规则，再接收挑战与复核。凭证只绑定当版范围，不跨版本自动沿用。"
      footerRight="miner.py · service.py · validator.py · certificate.py"
    >
      <div style={{ display: "flex", flexDirection: "column", height: "100%" }}>
        {/* Header */}
        <Reveal progress={pTitle} offsetY={20}>
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "flex-end",
              marginBottom: 40,
            }}
          >
            <h2
              style={{
                margin: 0,
                fontSize: 56,
                fontWeight: 800,
                letterSpacing: "-0.035em",
                lineHeight: 1.12,
                color: COLORS.white,
              }}
            >
              把<span style={{ color: COLORS.lime }}>签名证据</span>
              交给验证者复算
            </h2>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 19,
                color: COLORS.forestMuted,
                paddingBottom: 6,
              }}
            >
              5-STAGE DETERMINISTIC WORKFLOW
            </div>
          </div>
        </Reveal>

        {/* SVG Pipeline Connector + 5 Stage Columns */}
        <div style={{ position: "relative", flex: 1 }}>
          {/* Top SVG Signal Rail */}
          <svg
            width="1752"
            height="72"
            viewBox="0 0 1752 72"
            style={{ display: "block", marginBottom: 8 }}
          >
            <line
              x1="70"
              y1="36"
              x2="1682"
              y2="36"
              stroke={COLORS.forestBorder}
              strokeWidth="2.5"
            />
            <line
              x1="70"
              y1="36"
              x2={70 + 1612 * pRail}
              y2="36"
              stroke={COLORS.lime}
              strokeWidth="3.5"
            />
            {STAGES.map((st, idx) => {
              const cx = 70 + idx * 403;
              const active = pRail >= idx * 0.22;
              return (
                <g key={st.step}>
                  <circle
                    cx={cx}
                    cy={36}
                    r={22}
                    fill={active ? COLORS.forestBrand : COLORS.forestDark}
                    stroke={active ? COLORS.lime : COLORS.forestBorder}
                    strokeWidth="2.5"
                  />
                  <text
                    x={cx}
                    y={42}
                    textAnchor="middle"
                    fill={active ? COLORS.limeBright : COLORS.forestMuted}
                    fontFamily={FONTS.mono}
                    fontSize="17"
                    fontWeight="800"
                  >
                    {st.step}
                  </text>
                  {idx < STAGES.length - 1 && (
                    <polyline
                      points={`${cx + 195},27 ${cx + 207},36 ${cx + 195},45`}
                      fill="none"
                      stroke={active ? COLORS.lime : COLORS.forestBorder}
                      strokeWidth="2.5"
                      strokeLinecap="round"
                      strokeLinejoin="round"
                    />
                  )}
                </g>
              );
            })}
          </svg>

          {/* 5 Architectural Columns */}
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(5, 1fr)",
              gap: 32,
              marginTop: 12,
            }}
          >
            {STAGES.map((st, idx) => {
              const p = springProgress(frame, 10 + idx * 6);
              return (
                <Reveal key={st.step} progress={p} offsetY={22}>
                  <div
                    style={{
                      borderTop: `2px solid ${idx >= 1 ? COLORS.forestBorder : COLORS.forestMuted}`,
                      paddingTop: 18,
                      display: "flex",
                      flexDirection: "column",
                      gap: 12,
                    }}
                  >
                    <div
                      style={{
                        fontFamily: FONTS.mono,
                        fontSize: 16,
                        fontWeight: 700,
                        color: st.accent,
                        letterSpacing: "0.08em",
                      }}
                    >
                      {st.role}
                    </div>
                    <div
                      style={{
                        fontSize: 30,
                        fontWeight: 800,
                        color: COLORS.white,
                        letterSpacing: "-0.02em",
                      }}
                    >
                      {st.title}
                    </div>
                    <div
                      style={{
                        display: "flex",
                        flexDirection: "column",
                        gap: 12,
                        marginTop: 6,
                      }}
                    >
                      {st.bullets.map((b, bi) => (
                        <div
                          key={bi}
                          style={{
                            fontSize: 21,
                            lineHeight: 1.42,
                            color: COLORS.forestSub,
                            paddingLeft: 14,
                            borderLeft: `2px solid ${
                              bi === 2 ? COLORS.lime : COLORS.forestBorder
                            }`,
                          }}
                        >
                          {b}
                        </div>
                      ))}
                    </div>
                  </div>
                </Reveal>
              );
            })}
          </div>

          {/* v1 -> v2 Repair Loop SVG Ribbon */}
          <svg
            width="1752"
            height="92"
            viewBox="0 0 1752 92"
            style={{ display: "block", marginTop: 22 }}
          >
            <path
              d="M 876 14 L 876 58 L 1640 58 L 1640 18"
              fill="none"
              stroke={COLORS.lime}
              strokeWidth="2.5"
              strokeDasharray="8 6"
              opacity={pLoop}
            />
            <polyline
              points="1630,28 1640,14 1650,28"
              fill="none"
              stroke={COLORS.lime}
              strokeWidth="2.5"
              strokeLinecap="round"
              strokeLinejoin="round"
              opacity={pLoop}
            />
            <rect
              x="985"
              y="37"
              width="550"
              height="40"
              rx="7"
              fill={COLORS.forestDark}
              stroke={COLORS.forestBorder}
              strokeWidth="1.5"
              opacity={pLoop}
            />
            <text
              x="1260"
              y="63"
              textAnchor="middle"
              fill={COLORS.lime}
              fontFamily={FONTS.sans}
              fontSize="19"
              fontWeight="700"
              opacity={pLoop}
            >
              v1 有未解根因不出证 → 修复发布 v2 → 重新全量双审
            </text>
          </svg>
        </div>

        {/* Bottom Honest Architecture Split Strip */}
        <Reveal progress={pBottom} offsetY={16}>
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "1fr 1fr",
              gap: 44,
              borderTop: `1px solid ${COLORS.forestBorder}`,
              paddingTop: 22,
            }}
          >
            <div style={{ display: "flex", gap: 18, alignItems: "flex-start" }}>
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 17,
                  fontWeight: 800,
                  color: COLORS.forestDeep,
                  background: COLORS.lime,
                  padding: "4px 11px",
                  borderRadius: 5,
                  flexShrink: 0,
                  marginTop: 2,
                }}
              >
                REAL
              </span>
              <div style={{ fontSize: 21, lineHeight: 1.48, color: COLORS.white }}>
                <b>真实密码学与确定性账本：</b>调用真实{" "}
                <span style={{ fontFamily: FONTS.mono, color: COLORS.lime }}>
                  Bittensor SDK
                </span>{" "}
                本地 SR25519 签名验签，SQLite 写事务保护版本状态，SHA-256 绑定全部回执与凭证。
              </div>
            </div>

            <div style={{ display: "flex", gap: 18, alignItems: "flex-start" }}>
              <span
                style={{
                  fontFamily: FONTS.mono,
                  fontSize: 17,
                  fontWeight: 800,
                  color: COLORS.forestDeep,
                  background: COLORS.amberBorder,
                  padding: "4px 11px",
                  borderRadius: 5,
                  flexShrink: 0,
                  marginTop: 2,
                }}
              >
                LOCAL
              </span>
              <div style={{ fontSize: 21, lineHeight: 1.48, color: COLORS.forestSub }}>
                <b style={{ color: COLORS.white }}>本地演示 · 模拟积分 · 无真实代币：</b>
                单机进程内模拟身份并输出建议权重，不含主网部署或链上注册。
              </div>
            </div>
          </div>
        </Reveal>
      </div>
    </SlideFrame>
  );
};
