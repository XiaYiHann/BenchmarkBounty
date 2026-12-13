import React from "react";
import {useCurrentFrame} from "remotion";
import {Arrow, Capture, ease, Enter, line, Masthead, mono, palette as c, panel, pos, row, Title, Window} from "./design";

function Agent({first}: {first:boolean}) {
  const f = useCurrentFrame();
  const start = first ? 211 : 58;
  const end = first ? 548 : 606;
  const n = first ? 32 : 10;
  // One shared clock, from the left edge to the deadline. The first reply is
  // deliberately earlier for B. A is the only one to complete the task.
  const travel = Math.min(1, Math.max(0,(f-51)/78));
  const tip = travel*646;
  return <Enter at={27} style={{...panel, position:"relative", height:385, width:856, padding:"34px 40px"}}>
    <div style={{...row, height:67}}>
      <span style={{fontSize:57, fontWeight:660, letterSpacing:-2}}>Agent {first?"A":"B"}</span>
      <span style={{fontSize:36, color:c.white, fontWeight:550}}>{first?"完成真实任务":"迎合错误标准"}</span>
    </div>
    <div style={{...pos(150,40), width:774, height:95, borderBottom:"1px solid "+c.line}}>
      <div style={{...pos(37), height:2, width:774, background:c.line}}/>
      {Array.from({length:n},(_,i) => {
        const left = start + i*(end-start)/(n-1);
        return <div key={i} style={{...pos(16,left), height:43, width:8, borderRadius:2,
          opacity:Math.min(1, Math.max(0,(tip-left)/12)), background:first?c.blue:c.muted}}/>;
      })}
      <div style={{...pos(1,646), height:78, borderLeft:"2px dashed "+c.muted}}/>
      <div style={{...pos(-25,622), fontSize:24, color:c.muted}}>截止</div>
      {!first && [667,728].map((x,i) =>
        <div key={x} style={{...pos(16,x), width:8, height:43, borderRadius:2,
          background:c.fail, opacity:ease(f,130+6*i,5)}}/>
      )}
      <div style={{...pos(-1,tip), height:76, width:3, background:c.white, opacity:1-ease(f,126,7)}}/>
      <div style={{...pos(-25,start-19), fontSize:24, color:c.white, opacity:ease(f,first?77:58,6)}}>首字</div>
    </div>
    <Enter at={140} style={{...row, ...pos(269,40), right:40, height:80}}>
      <span style={{fontSize:35, color:c.muted}}>{first?"按时交齐":"超时未交齐"}</span>
      <Arrow width={88}/>
      <span style={{fontSize:50, fontWeight:650, color:first?c.fail:c.white}}>{first?"评分被低估":"拿到高分"}</span>
    </Enter>
  </Enter>;
}

export function Motivation() {
  return <>
    <Masthead index={1} label="概念示意"/>
    <Title size={91}>优秀的 <span style={{color:c.blue}}>Agent</span>，如何证明自己的能力？</Title>
    <Enter at={15} style={{...pos(305), fontSize:44, color:c.muted}}>
      客户要按时交付，评分器却只看谁先回复。
    </Enter>
    <div style={{...pos(432), right:0, ...row}}>
      <Agent first/><Agent first={false}/>
    </div>
    <Enter at={171} style={{...pos(891), fontSize:69, fontWeight:650, letterSpacing:-2}}>
      评测有缺陷，市场就会<span style={{color:c.blue}}>选错赢家。</span>
    </Enter>
  </>;
}

function Score({name, value, win, ok}: {name:string; value:number; win:boolean; ok:boolean}) {
  return <div style={{...row, width:550, boxSizing:"border-box", borderLeft:"1px solid "+c.line,
    padding:"0 49px", height:118}}>
    <span style={{fontSize:43, fontWeight:550}}>{name}</span>
    <div style={{...mono, fontSize:79, color:win?(ok?c.pass:c.fail):c.white, letterSpacing:-4}}>
      {value}<span style={{color:c.muted, fontSize:50, letterSpacing:-2}}>/64</span>
    </div>
  </div>;
}

export function Evidence() {
  const f = useCurrentFrame();
  const cross = ease(f,94,14);
  const fixed = f>=101;
  const summary = ease(f,199,14);
  const zoom = ease(f,10,85)*.014 + ease(f,112,78)*.012;
  const w = 650*(1-zoom);
  return <>
    <Masthead index={2} label="AI INFRA　/　实测"/>
    <Title size={71}>同样的输出，不同的评分规则，完全不同的胜者。</Title>
    <Enter at={6} style={{...pos(272), fontSize:35, fontWeight:500, color:c.muted}}>
      A100　·　Qwen3-8B　·　128 签核行　·　事先冻结 8.403 s 时限　·　64 对输出逐一相同
    </Enter>
    <Window top={358} height={350}>
      <Capture name="infra-v1" x={360-w/2} w={w} y={173-175*w/1744}/>
      <Capture name="infra-v2" x={360-w/2} w={w} y={173-175*w/1744} alpha={cross}/>
    </Window>
    <div style={{...pos(740), right:0, ...row, height:135, opacity:(1-summary)*(1-Math.sin(cross*Math.PI))}}>
      <div style={{fontSize:47, fontWeight:650, display:"flex", alignItems:"center", gap:25}}>
        <span style={{...mono, fontSize:54, color:c.blue}}>{fixed?"v2":"v1"}</span>
        {fixed?"完整交付 32 Token":"只看首 Token"}
      </div>
      <div style={{display:"flex"}}>
        <Score name="轮转" value={fixed?0:64} win={!fixed} ok={fixed}/>
        <Score name="串行" value={fixed?31:32} win={fixed} ok={fixed}/>
      </div>
    </div>
    <Enter at={208} len={12} style={{...pos(728), right:0}}>
      <div style={{fontSize:68, fontWeight:660, letterSpacing:-1}}>
        <span style={{color:c.blue}}>65</span> 条判定反转　·　<span style={{color:c.blue}}>8/8</span> 组胜负判反
      </div>
      <div style={{fontSize:33, color:c.muted, marginTop:8}}>评测目标失准导致选型反转，没有证据表明调度器主动作弊。</div>
    </Enter>
    <div style={{...line(923), opacity:ease(f,128,13), ...row, height:105, fontSize:32}}>
      <b>MATH-500</b>
      <span style={{color:c.muted}}>5,709 条中有 84 条等值答案被误拒，其中 50 条源于排版差异。</span>
      <b style={{color:c.pass, fontSize:39}}>修复后　84 → 0</b>
    </div>
  </>;
}
