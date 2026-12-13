import React from "react";
import {Img,staticFile,interpolate,Easing,useCurrentFrame} from "remotion";

export const WIDTH=1920, HEIGHT=1080, TOTAL_FRAMES=1800, FPS=30;
export const paper="#f3f0e8", ink="#0e1621", blue="#204bda", green="#256144", red="#9b362f", line="#c1c0b9", grey="#8a8a8a";
export const mono:React.CSSProperties={fontFamily:"Menlo, monospace",fontSize:24,letterSpacing:0};
export const ease=(f:number,start:number,len=20)=>interpolate(f,[start,start+len],[0,1],{
 extrapolateLeft:"clamp",extrapolateRight:"clamp", easing:Easing.bezier(.42,0,.2,1)});
export function Enter({at=0,children,style}:{at?:number;children:React.ReactNode;style?:React.CSSProperties}){
 const t=ease(useCurrentFrame(),at,16);
 return <div style={{...style,opacity:t,transform:`translateY(${(1-t)*23}px)`}}>{children}</div>
}
export function Header({label,dark=false}:{label:string;dark?:boolean}){
 return <div style={{display:"flex",justifyContent:"space-between",alignItems:"center",height:80,flexShrink:0,borderBottom:"1px solid "+(dark?"#3d3d3d":line)}}>
 <b style={{fontSize:26,letterSpacing:1}}>B²　BENCHMARK BOUNTY</b>
 <span style={{...mono,color:dark?"#f2f2f2":"#34414e"}}>{label}</span></div>
}
// Coordinates use a 480-unit wide reference. The original is 2880 pixels wide.
export function Shot({name,x,y,w,h,zoom=1,opacity=1}:{name:string;x:number;y:number;w:number;h:number;zoom?:number;opacity?:number}){
 return <div style={{position:"absolute",inset:0,overflow:"hidden",opacity,borderRadius:3}}>
 <Img src={staticFile("captures/"+name+".png")} style={{position:"absolute",width:480*zoom/w*100+"%",left:(.5-(x/w+.5)*zoom)*100+"%",top:(.5-(y/h+.5)*zoom)*100+"%"}}/>
 </div>
}
