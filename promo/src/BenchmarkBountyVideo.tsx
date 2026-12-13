import React from "react";
import {AbsoluteFill,Audio,Sequence,staticFile,useCurrentFrame} from "remotion";
import {Header,Shot,Enter,mono,ease,paper,ink,blue,red,green,line,grey} from "./design";

const between:React.CSSProperties={display:"flex",alignItems:"center",justifyContent:"space-between"};
function Hook(){
 const f=useCurrentFrame(), t=ease(f,121,17);
 return <>
 <Header dark label="01   /   BITTENSOR     +     TRACK 1"/>
 <div style={{position:"absolute",top:149,left:88,right:88,opacity:1-t,transform:`translateY(${-45*t}px)`}}>
 {["Lium commoditized Compute.","Chutes commoditized Inference.","Affine commoditized Model Improvement."].map((s,i)=>
 <Enter key={s} at={i*16} style={{fontSize:83,letterSpacing:-3,fontWeight:600,lineHeight:1.56}}>{s.split(" commoditized ")[0]} <span style={{color:grey}}>commoditized</span> {s.split(" commoditized ")[1]}</Enter>)}
 <Enter at={62} style={{borderTop:"1px dashed #3d3d3d",marginTop:53,paddingTop:50,fontSize:103,letterSpacing:-4}}>Who commoditizes<br/><b>Benchmark Integrity?</b></Enter>
 </div>
 <Enter at={129} style={{marginTop:65}}>
 <div style={{fontSize:54}}>同一张 A100　 /　 同一模型 Qwen3-8B</div>
 <div style={{fontSize:54,marginTop:12}}>64 对输出逐一相同，每条 32 Token。</div>
 <div style={{...between,borderBottom:"1px solid #3d3d3d",marginTop:40}}>
 <b style={{fontSize:352,letterSpacing:-20,lineHeight:1.15}}>8/8</b><b style={{fontSize:129}}>组胜负全部判反</b></div>
 <div style={{fontSize:54,marginTop:52}}>要求按时交满 32 Token，评分器却只看首 Token 时延。</div>
 </Enter></>
}
function Cases(){
 const f=useCurrentFrame(), v=ease(f,105,15), m=ease(f,230,16);
 const zoom=1+.083*ease(f,12,89)+.012*ease(f,116,85)-.017*m;
 return <>
 <Header label="02   /   VIEW 01     +     SCORING RULES"/>
 <div style={{...between,height:135,fontSize:55,fontWeight:700}}>
 <span>{f<238?"AI Infra　/　"+(f<113?"v1  首 Token 达标":"v2  按时交满 32 Token"):"MATH-500　/　M266　数值相同，排版不同"}</span>
 <span style={{color:f<113?red:green}}>{f<113?"轮转胜":f<238?"串行胜　·　8/8 反转":"0/16 → 16/16"}</span></div>
 <div style={{position:"relative",width:1370,height:730,margin:"0 auto"}}>
 {["infra1","infra2","math"].map((name,i)=><Shot key={name} name={name} x={20} y={110.5} w={270} h={730*270/1370} zoom={zoom} opacity={[1,v,m][i]}/>)}
 </div>
 <div style={{textAlign:"center",marginTop:27,fontSize:38,color:"#34414e"}}>{f<238?
 (f<113?"轮转 64/64　　串行 32/64　　·　　只看谁先开口":"轮转 0/64　　串行 31/64　　·　　同一时限 8.403 秒"):
 "5,709 条可核对记录中，84 条等值答案被误拒。没有证据表明模型作弊。"}</div>
 </>
}
function Discovery(){
 const f=useCurrentFrame(), step=f<120?0:f<225?1:2;
 return <>
 <Header label="03   /   VIEW 01     +     BENCHMARK DISCOVERY"/>
 <div style={{...between,height:164,fontSize:62,fontWeight:700}}>
 <span>找到适合任务的评测</span><span style={{color:[green,"#895024",red][step]}}>{["AI Infra  ·  Integrity 已审计","Utility  ·  需业务实证","Coding  ·  待悬赏覆盖"][step]}</span></div>
 <div style={{...between,alignItems:"flex-start"}}>
 <div style={{position:"relative",width:1008,height:576}}>
 {["infra1","utility","coding"].map((name,i)=><Shot key={name} name={name} x={29} y={315} w={252} h={144} opacity={i?ease(f,i===1?112:217,15):1}/>)}
 <div style={{position:"absolute",left:[29,273,503][step],top:[186,127,184][step],
 width:[159,207,159][step],height:[102,48,102][step],border:"4px solid "+[green,"#895024",red][step],
 borderRadius:3,opacity:ease(f,[12,120,225][step],10)}}/>
 </div>
 <div style={{width:677}}>
 {["Compute","Training","Inference","Evaluation","Evaluation Integrity"].map((s,i)=>
 <Enter key={s} at={i*10} style={{borderTop:"1px solid "+line,height:113,...between,color:i===4?blue:ink}}>
 <div><div style={{...mono,fontSize:20,marginBottom:6}}>{["Lium · Targon","Affine","Chutes · Engy","Benchmark","Benchmark Bounty"][i]}</div>
 <b style={{fontSize:44,letterSpacing:-1}}>{s}</b></div><span style={{fontSize:40}}>{i<4?"↓":"B²"}</span></Enter>)}
 </div></div>
 <Enter at={64} style={{borderTop:"1px solid "+line,marginTop:32,paddingTop:26}}>
 <div style={{...mono,color:"#57616b"}}>AFFINE  /  迭代闭环</div>
 <div style={{...between,fontSize:46,fontWeight:600,marginTop:22}}>{["Benchmark v1","挑战","验证","修复","Benchmark v2"].map((s,i)=><React.Fragment key={s}>{i>0&&<span style={{color:blue}}>→</span>}<span>{s}</span></React.Fragment>)}</div>
 </Enter></>
}
function Chain(){
 const f=useCurrentFrame(),t=ease(f,106,34);
 return <>
 <Header dark label="04   /   VIEW 03     +     LOCAL DEVNET"/>
 <div style={{...between,fontSize:53,height:97,flexShrink:0}}><b>4 个独立 OS 进程　/　HTTP</b><span>SR25519 双向验签</span></div>
 <div style={{position:"relative",height:815-429*t,flexShrink:0,overflow:"hidden"}}>
 <Shot name="subnet" x={28} y={26+105*t} w={424} h={(815-429*t)*424/1744}/>
 </div>
 <div style={{opacity:ease(f,138,14),position:"absolute",top:590,left:88,right:88}}>
 {[
 ["YUMA  /  两条开发链","NetUID","Yuma 区块","矿工侧归一比例"],
 ["AI Infra · B","4","#4243","35 / 35 / 15 / 15"],
 ["MATH-500 · A","6","#4704","70 /  0 / 15 / 15"],
 ["Retrieval · B","3","#752","35 / 35 / 15 / 15"]
 ].map((row,i)=><div key={i} style={{...mono,display:"grid",gridTemplateColumns:"30% 18% 22% 30%",alignItems:"center",height:i?85:58,padding:"0 24px",fontSize:i?39:25,color:i?"#f2f2f2":grey,borderTop:"1px solid #3d3d3d",background:i&&f>=145+(i-1)*58&&f<203+(i-1)*58?"#292929":"#171717"}}>{row.map((s,j)=><span key={j} style={{whiteSpace:"pre",textAlign:j===3?"right":"left"}}>{s}</span>)}</div>)}
 </div>
 <div style={{position:"absolute",bottom:35,fontSize:32}}>本地单验证者开发链 A / B　·　模拟积分与开发链排放分账　·　无真实 TAO</div>
 </>
}
function Ledger(){
 const f=useCurrentFrame();
 return <>
 <Header label="05   /   VIEW 01     +     MATH-500 RECEIPT"/>
 <div style={{...between,alignItems:"flex-start",marginTop:42}}>
 <div style={{position:"relative",width:669,height:867}}><Shot name="receipt" x={285} y={85} w={169} h={867*169/669} zoom={1+.014*ease(f,0,100)}/></div>
 <div style={{width:1004}}>
 <div style={{fontSize:62,fontWeight:700}}>两轮共 100 模拟积分</div>
 {["唯一有效根因","双人独立全审，每人每版 7.5 分","重复或无效挑战"].map((s,i)=>
 <Enter key={s} at={i*9} style={{...between,height:111,borderBottom:"1px solid "+line,fontSize:38}}>{s}<b style={{fontSize:55,color:i===2?red:green}}>{["70","15 + 15","0"][i]}</b></Enter>)}
 <div style={{fontSize:35,marginTop:25}}>修复后重新全审，签发限定范围、可撤销的证书。</div>
 <Enter at={77} style={{background:"#faf9f5",border:"1px solid "+line,borderRadius:3,padding:"32px 37px",marginTop:45}}>
 <div style={{...mono,color:"#57616b"}}>价值框架　/　VALUE FRAMEWORK</div>
 <div style={{fontSize:60,fontWeight:700,margin:"20px 0",letterSpacing:-2}}>Economic Value ∝ <span style={{color:blue}}>D × I × U</span></div>
 <div style={{fontSize:33}}>D 真实需求　　 I 可信度　　 U 实际效用</div>
 <div style={{fontSize:32,marginTop:26,color:green}}>MVP 已验 Integrity　<span style={{color:"#895024"}}>Utility 待试点</span></div>
 </Enter></div></div></>
}
function Finale(){
 return <>
 <Enter style={{fontSize:62,fontWeight:700,marginTop:85,letterSpacing:2}}>B²　BENCHMARK BOUNTY</Enter>
 <Enter at={8} style={{fontSize:143,lineHeight:1.01,fontWeight:700,letterSpacing:-6,marginTop:99}}>Trusted Evaluation<br/>for Everyone.</Enter>
 <Enter at={21} style={{fontSize:49,marginTop:45}}>让每个人都能获得值得信任的评测标准</Enter>
 <Enter at={32} style={{fontSize:44,color:"#f2f2f2",marginTop:64}}>Anyone can build · challenge · prove · find the right AI.</Enter>
 <Enter at={39} style={{...between,...mono,fontSize:33,marginTop:106,borderTop:"1px solid #3d3d3d",paddingTop:36}}>
 <span>github.com/XiaYiHann/BenchmarkBounty</span><span>Bittensor Track 1 · EthanXIA</span></Enter></>
}
const starts=[0,270,660,1020,1380,1620,1800];
export function BenchmarkBountyVideo(){
 return <AbsoluteFill>
 <Audio src={staticFile("soundtrack.wav")}/>
 {[Hook,Cases,Discovery,Chain,Ledger,Finale].map((Scene,i)=>{
 const dark=[0,3,5].includes(i);
 return <Sequence key={i} from={starts[i]} durationInFrames={starts[i+1]-starts[i]}>
 <AbsoluteFill style={{background:dark?"#111111":paper,color:dark?"#f2f2f2":ink,padding:"0 88px",fontFamily:'"Helvetica Neue",Arial,"PingFang SC",sans-serif',fontVariantNumeric:"tabular-nums"}}><Scene/></AbsoluteFill>
 </Sequence>})}</AbsoluteFill>
}
