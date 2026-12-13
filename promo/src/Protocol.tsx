import React from "react";
import {useCurrentFrame} from "remotion";
import {Arrow, Capture, ease, Enter, line, Masthead, mono, palette as c, panel, pos, row, Title, Window} from "./design";

const steps = [
  ["发布","Creator"], ["挑战","Miner"], ["复核","2 Audit + Validator"], ["认证","v1 → v2"],
];

function Workflow({active}:{active:number}) {
  return <div style={{...pos(903), right:0, ...row}}>
    {steps.map(([action,who],i) =>
      <React.Fragment key={action}>
        {i>0 && <Arrow color={active>=i?c.blue:c.line} width={60}/>}
        <div style={{width:345, paddingTop:15, borderTop:"3px solid "+(active>=i?c.blue:c.line)}}>
          <div style={{fontSize:42, fontWeight:650, color:active===i?c.white:c.muted}}>
            <span style={{...mono, marginRight:22, fontSize:32, color:active>=i?c.blue:c.muted}}>0{i+1}</span>
            {action}
          </div>
          <div style={{...mono, marginTop:6, fontSize:26, color:active===i?c.white:c.muted}}>{who}</div>
        </div>
      </React.Fragment>
    )}
  </div>;
}

export function Protocol() {
  const f = useCurrentFrame();
  const active = f<100?0:f<195?1:f<278?2:3;
  const cut = ease(f,95,11);
  const marketScroll = ease(f,26,40);
  const boardScroll = ease(f,126,41);
  const proof = ease(f,273,12);
  const height = (1-cut)*(388+106*marketScroll) + cut*(494+42*boardScroll) - 24*proof;
  const captions = [
    "维护者在评测广场发布规则，锁定赏金，请社区审计。",
    "矿工认领悬赏，提交能复现评分错误的反例。",
    "两名审计者分别检查全部记录，验证者复算争议项。",
    "修复后重新全审。通过的版本获得限定范围、可撤销的证书。",
  ];
  const from = [0,100,195,278][active];
  return <>
    <Masthead index={3} label="评测广场　/　悬赏任务"/>
    <Title size={71}>Benchmark Bounty 让社区审计评测标准。</Title>
    <Enter key={active} at={from} len={9} distance={9} style={{...pos(260), fontSize:36, color:c.white}}>
      {captions[active]}
    </Enter>
    <Window top={337+(536-height)/2} height={height}>
      <Capture name="market" x={36} w={648} y={109*marketScroll}/>
      <Capture name="bounties" x={36} w={648} y={209*boardScroll} alpha={cut}/>
      <div style={{...pos(359,19), width:1706, height:164, boxSizing:"border-box",
        border:"3px solid "+c.blue, opacity:ease(f,194,12)*(1-proof), borderRadius:3}}/>
      <Capture name="infra-v2" x={36} w={648} y={151} alpha={proof}/>
    </Window>
    <Workflow active={active}/>
  </>;
}

const split = [
  [70,"缺陷发现","按根因去重，重复或无效得 0"],
  [15,"独立审计 A","两版全审，每版 7.5"],
  [15,"独立审计 B","两版全审，每版 7.5"],
] as const;

export function Incentives() {
  const f = useCurrentFrame();
  const shrink = ease(f,112,26);
  // Move the labels horizontally before the number cards collapse.
  const slide = ease(f,103,14);
  const zoom = ease(f,157,88);
  const span = 632-22*zoom;
  return <>
    <Masthead index={4} label="激励分配　/　验证与证据"/>
    <Title size={72}>100 模拟积分，奖励找错，也奖励认真复核。</Title>
    <div style={{...pos(291), right:0, ...row}}>
      {split.map(([value,label,note],i) =>
        <Enter key={label} at={6+i*9} style={{...panel, width:568, position:"relative", height:365-204*shrink}}>
          <div style={{...pos(12-5*shrink,31), ...mono, fontSize:132-40*shrink, letterSpacing:-6,
            color:c.blue, lineHeight:1.2}}>{value}</div>
          <div style={{...pos(175-139*shrink,31+167*slide), fontSize:48-9*shrink, fontWeight:640}}>{label}</div>
          <div style={{...pos(273-170*shrink,31), fontSize:30-3*shrink, color:c.muted}}>{note}</div>
        </Enter>
      )}
    </div>
    <div style={{...pos(717-232*shrink), ...row, right:0, fontSize:37-5*shrink, fontWeight:550}}>
      <span>先承诺，再揭示　<span style={{...mono,color:c.muted,fontSize:30-3*shrink}}>Commit–Reveal</span></span>
      <span>查出缺陷与复核通过，报酬相同。</span>
    </div>
    <div style={{...line(845-289*shrink), ...row, height:87, fontSize:33, color:c.white}}>
      <span><b style={{color:c.blue}}>4 + 1</b>　4 个矿工进程 + 1 个验证者进程</span>
      <span>本地开发链　/　Yuma 矿工侧激励</span>
    </div>
    <div style={{opacity:ease(f,134,15)}}>
      <Window top={645} height={295}>
        <Capture name="yuma" x={360-span/2} w={span} y={234.5-147.5*span/1744}/>
      </Window>
    </div>
    <div style={{...pos(978), fontSize:31, color:c.muted}}>
      本地单验证者开发链　·　模拟积分与开发链排放分账　·　无真实 TAO
    </div>
  </>;
}
