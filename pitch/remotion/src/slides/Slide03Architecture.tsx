import React from "react";
import { useCurrentFrame } from "remotion";
import { COLORS, FONTS, Reveal, SlideFrame, springProgress } from "../theme";
import { DEVNET_PROOFS } from "../data";

export const SLIDE_03_DURATION = 70;

const STAGES = [
  { step: "01", role: "PUBLISHER", title: "冻结契约", desc: "锁定数据快照、评分规则与 100 模拟积分预算" },
  { step: "02", role: "CHALLENGERS ×2", title: "承诺揭示", desc: "独立 HTTP 进程 · 挑战证据层先承诺后带盐揭示" },
  { step: "03", role: "AUDITORS ×2", title: "双路全审", desc: "两套独立实现 100% 覆盖 · 同版挑战者禁自审" },
  { step: "04", role: "VALIDATOR", title: "O(k) 抽检", desc: "SR25519 双向验签 · 定点复算与随机抽样裁决" },
  { step: "05", role: "SUBTENSOR", title: "Yuma 与凭证", desc: "set_weights + BLAKE2b 摘要上链 · 签发可撤销凭证" },
] as const;

export const Slide03Architecture: React.FC = () => {
  const frame = useCurrentFrame();
  const pTitle = springProgress(frame, 1);
  const pPipe = springProgress(frame, 8);
  const pProofs = springProgress(frame, 20);

  return (
    <SlideFrame
      dark
      sectionCode="03 / SUBNET ARCHITECTURE"
      sectionLabel="1 VALIDATOR + 4 OS HTTP MINERS · BITTENSOR V11 · LOCAL SUBTENSOR YUMA"
      rightLabel="python -m subnet --verify"
      footerLeft="单机 single authority 开发链与单验证者实测（总排放约一半归验证者），与买方 100 模拟积分严格分账，无真实 TAO。"
      footerRight="evidence/infra/ · evidence/subnet/"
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
                color: COLORS.darkInk,
              }}
            >
              4 独立进程跑通 Bittensor v11 协议与{" "}
              <span style={{ color: COLORS.cobaltLight }}>三任务 Yuma 共识</span>
            </h2>
            <div style={{ fontSize: 21, color: COLORS.darkSub, marginTop: 8 }}>
              承诺-揭示位于挑战证据层（开发链直接提交权重，未开链上 CR）· 矿工端口通过本机进程管道引导
            </div>
          </div>
        </Reveal>

        {/* 5-Stage Architectural Pipeline */}
        <Reveal progress={pPipe} offsetY={14}>
          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(5, 1fr)",
              gap: 18,
            }}
          >
            {STAGES.map((st) => (
              <div
                key={st.step}
                style={{
                  background: COLORS.darkSurface,
                  border: `1px solid ${COLORS.darkBorder}`,
                  borderTop: `2px solid ${st.step === "05" ? COLORS.cobaltLight : COLORS.darkBorderStrong}`,
                  borderRadius: 3,
                  padding: "18px 20px",
                }}
              >
                <div
                  style={{
                    display: "flex",
                    justifyContent: "space-between",
                    fontFamily: FONTS.mono,
                    fontSize: 14,
                    fontWeight: 700,
                    color: COLORS.darkMuted,
                    marginBottom: 8,
                  }}
                >
                  <span style={{ color: COLORS.cobaltLight }}>{st.step}</span>
                  <span>{st.role}</span>
                </div>
                <div style={{ fontSize: 24, fontWeight: 800, color: COLORS.darkInk, marginBottom: 8 }}>
                  {st.title}
                </div>
                <div style={{ fontSize: 17, lineHeight: 1.45, color: COLORS.darkSub }}>
                  {st.desc}
                </div>
              </div>
            ))}
          </div>
        </Reveal>

        {/* 3 Verified Local Subtensor Devnet Proof Cards */}
        <Reveal progress={pProofs} offsetY={14}>
          <div>
            <div
              style={{
                fontFamily: FONTS.mono,
                fontSize: 15,
                fontWeight: 700,
                color: COLORS.darkMuted,
                letterSpacing: "0.08em",
                marginBottom: 12,
              }}
            >
              VERIFIED LOCAL DEVNET READBACK · 三类跨领域任务实测读回
            </div>
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "repeat(3, 1fr)",
                gap: 20,
              }}
            >
              {DEVNET_PROOFS.map((p) => (
                <div
                  key={p.key}
                  style={{
                    background: COLORS.darkSurface,
                    border: `1px solid ${COLORS.darkBorderStrong}`,
                    borderRadius: 3,
                    padding: "20px 22px",
                    display: "flex",
                    flexDirection: "column",
                    gap: 10,
                  }}
                >
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
                    <span style={{ fontSize: 20, fontWeight: 800, color: COLORS.darkInk }}>
                      {p.label}
                    </span>
                  </div>
                  <div style={{ fontFamily: FONTS.mono, fontSize: 14, color: COLORS.cobaltLight, fontWeight: 700 }}>
                    {p.chain}
                  </div>
                  <div style={{ fontSize: 17, color: COLORS.darkSub }}>{p.scope}</div>
                  <div
                    style={{
                      borderTop: `1px dashed ${COLORS.darkBorderStrong}`,
                      paddingTop: 10,
                      fontFamily: FONTS.mono,
                      fontSize: 15,
                      color: COLORS.darkInk,
                    }}
                  >
                    {p.blocks}
                  </div>
                  <div
                    style={{
                      display: "flex",
                      justifyContent: "space-between",
                      alignItems: "baseline",
                      fontFamily: FONTS.mono,
                    }}
                  >
                    <span style={{ fontSize: 14, color: COLORS.darkMuted }}>矿工激励归一</span>
                    <span style={{ fontSize: 21, fontWeight: 800, color: COLORS.passLight }}>
                      {p.split}
                    </span>
                  </div>
                  <div style={{ fontFamily: FONTS.mono, fontSize: 13.5, color: COLORS.darkMuted }}>
                    Incentive {p.incentive}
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
