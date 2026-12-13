import React from "react";
import {useCurrentFrame} from "remotion";
import {Arrow, Brand, ease, Enter, line, Masthead, palette as c, panel, pos, row, Title} from "./design";

const sectors = [
  ["AI Infra","推理时限"], ["Math","数值等价"], ["Retrieval","检索去重"],
  ["Coding","仓库修复"], ["Robotics","工业质检"], ["Research","科研证明"],
];
// The six diagrams share one 48-unit technical drawing grid.
function Glyph({index}:{index:number}) {
  return <svg width={57} height={57} viewBox="0 0 48 48" stroke={index<3?c.blue:c.muted}
    strokeWidth="2.45" fill="none" strokeLinejoin="round" strokeLinecap="round">
    {[
      <path d="M9 9H39V39H9Z M17 17H31V31H17Z M15 3v6 M24 3v6 M33 3v6 M15 39v6 M24 39v6 M33 39v6 M3 15h6 M3 24h6 M3 33h6 M39 15h6 M39 24h6 M39 33h6"/>,
      <path d="M4 23h6l6 16L24 8h20 M27 21l13 14 M27 35l13-14"/>,
      <><circle cx="20" cy="20" r="15"/><path d="M31 31l12 12 M12 16h16 M12 23h10"/></>,
      <path d="M15 12L3 24l12 12 M33 12l12 12-12 12 M28 6l-8 36"/>,
      <><path d="M4 41h28 M11 40v-6h14v6 M14 34L8 16 M20 34l-5-19 M14 10h19l5 8-5 4-5-6H16 M35 21v7l-5 4 M35 28l6 4"/><circle cx="11" cy="12" r="5"/></>,
      <path d="M9 4h21l9 9v31H9Z M29 4v10h10 M16 19h7 M16 26h16 M16 34h11"/>,
    ][index]}
  </svg>;
}

export function Economy() {
  const f=useCurrentFrame();
  return <>
    <Masthead index={5} label="评测生态"/>
    <Title size={78}>Building the Trusted Benchmark Economy</Title>
    <Enter at={5} style={{...pos(273), color:c.muted, fontSize:37}}>
      让选模型的人找到可信评测，让维护评测的人持续获得反馈。
    </Enter>
    <div style={{...pos(371), display:"grid", gridTemplateColumns:"repeat(3, 568px)", gap:20}}>
      {sectors.map(([name,task],i) => <Enter key={name} at={10+i*5} style={{
        ...panel, height:153, display:"flex", alignItems:"center", gap:25, padding:"0 27px"}}>
        <Glyph index={i}/>
        <div>
          <div style={{fontSize:43, fontWeight:640, letterSpacing:-1.5}}>{name}</div>
          <div style={{fontSize:25, marginTop:5, color:c.muted}}>{task}</div>
        </div>
        <div style={{fontSize:25, color:i<3?c.pass:c.warn, marginLeft:"auto"}}>
          {i<3?"已验原型":"规划示例"}
        </div>
      </Enter>)}
    </div>
    <Enter at={49} style={{...pos(757), right:0}}>
      <div style={{...row, padding:"0 62px"}}>
        {["开放供给","社区认可","评测采用","持续迭代"].map((v,i)=>
          <React.Fragment key={v}>
            {i>0 && <Arrow width={135} color={f>69+i*15?c.blue:c.line}/>}
            <div style={{fontSize:48, fontWeight:620, color:f>=65+i*15?c.white:c.muted}}>{v}</div>
          </React.Fragment>)}
      </div>
      <svg width={1744} height={60} viewBox="0 0 1744 60" fill="none">
        <path d="M1587 3V39H157V5l-10 10m10-10 10 10" stroke={c.blue} strokeWidth={2}
          pathLength={1} strokeDasharray="1" strokeDashoffset={1-ease(f,115,32)}/>
      </svg>
    </Enter>
    <Enter at={124} style={{...line(931), ...row, height:109, fontSize:34}}>
      <span>Lium <span style={{color:c.muted}}>（算力）</span></span>·
      <span>Chutes <span style={{color:c.muted}}>（推理）</span></span>·
      <span>Affine <span style={{color:c.muted}}>（训练）</span></span>
      <Arrow width={92}/>
      <b>Benchmark Bounty <span style={{color:c.blue}}>（可信评测）</span></b>
    </Enter>
  </>;
}

export function Finale() {
  return <>
    <Enter at={0} style={pos(78)}><Brand big/></Enter>
    <Enter at={6} style={{...pos(244), fontSize:149, letterSpacing:-8, fontWeight:690, lineHeight:1.04}}>
      Trusted Evaluation<br/>for <span style={{color:c.blue}}>Everyone.</span>
    </Enter>
    <Enter at={20} style={{...pos(634), fontSize:53, fontWeight:630, letterSpacing:1}}>
      BUILD. CHALLENGE. VERIFY.
    </Enter>
    <Enter at={32} style={{...pos(761), fontSize:40, fontWeight:520, color:c.muted}}>
      <span style={{color:c.white}}>MATH-500　/　</span>5,709 Evaluated　·　84 → 0 Discrepancies　·　70 / 30 Incentives
    </Enter>
    <Enter at={43} style={{...line(909), ...row, fontSize:35, height:116, fontWeight:530}}>
      <span>github.com/XiaYiHann/BenchmarkBounty</span>
      <span>Bittensor Track 1　·　EthanXIA</span>
    </Enter>
  </>;
}
