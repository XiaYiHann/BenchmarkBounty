import React, {CSSProperties, ReactNode, useEffect, useState} from "react";
import {
  Img, cancelRender, continueRender, delayRender, Easing,
  interpolate, staticFile, useCurrentFrame,
} from "remotion";

export const WIDTH = 1920, HEIGHT = 1080, TOTAL_FRAMES = 1800, FPS = 30;
export const palette = {
  bg: "#0B0F17", card: "#111827", blue: "#4D7CFF", white: "#F8FAFC",
  muted: "#94A3B8", line: "#283344", pass: "#34D399", fail: "#F87171", warn: "#FBBF24",
};
const c = palette;
export const body = '"Inter", "PingFang SC", "Noto Sans SC", sans-serif';
export const mono: CSSProperties = {
  fontFamily: '"IBM Plex Mono", "PingFang SC", "Noto Sans SC", monospace',
  fontWeight: 500, letterSpacing: 0, fontVariantNumeric: "tabular-nums",
};
export const row: CSSProperties = {
  display: "flex", alignItems: "center", justifyContent: "space-between",
};
export const panel: CSSProperties = {
  border: "1px solid " + c.line, borderRadius: 3, background: c.card, boxSizing: "border-box",
};
export const line = (top: number): CSSProperties => ({
  position: "absolute", left: 0, right: 0, top, borderTop: "1px solid " + c.line,
});
export const pos = (top: number, left = 0): CSSProperties => ({
  position: "absolute", top, left,
});
export const ease = (f: number, start: number, len = 16) =>
  interpolate(f, [start, start + len], [0, 1], {
    extrapolateLeft: "clamp", extrapolateRight: "clamp",
    easing: Easing.bezier(.35, 0, .17, 1),
  });

let fonts: Promise<unknown> | undefined;
export function Typefaces() {
  const [id] = useState(() => delayRender("Load bundled Inter and IBM Plex Mono"));
  useEffect(() => {
    fonts ??= Promise.all([
      new FontFace("Inter", "url(" + staticFile("fonts/Inter-latin.woff2") + ")", {weight:"100 900"}),
      new FontFace("IBM Plex Mono", "url(" + staticFile("fonts/IBMPlexMono-Medium-latin.woff2") + ")", {weight:"500"}),
    ].map(async face => document.fonts.add(await face.load())));
    fonts.then(() => continueRender(id)).catch(cancelRender);
  }, [id]);
  return null;
}

export function Enter({at = 0, style, children, distance = 16, len = 15}: {
  at?: number; style?: CSSProperties; children: ReactNode; distance?: number; len?: number;
}) {
  const t = ease(useCurrentFrame(), at, len);
  return <div style={{...style, opacity: t, transform: 'translateY(' + (1-t)*distance + 'px)'}}>{children}</div>;
}

export function Brand({big = false}: {big?: boolean}) {
  const size = big ? 67 : 48;
  return <div style={{display:"flex", alignItems:"center", gap:big ? 24 : 17, fontWeight:720,
      fontSize:big ? 43 : 28, letterSpacing:big ? .6 : .8}}>
    <div style={{background:c.blue, width:size, height:size, borderRadius:3, display:"grid",
      placeItems:"center", letterSpacing:-1, fontSize:size*.69}}>B²</div>
    <span>BENCHMARK BOUNTY</span>
    {big && <span style={{color:c.muted, fontWeight:550}}>/ BITTENSOR</span>}
  </div>;
}

export function Masthead({index, label}: {index:number; label:string}) {
  return <>
    <div style={{...row, ...pos(39), right:0}}>
      <Brand/>
      <div style={{display:"flex", alignItems:"center", gap:24, fontSize:27, fontWeight:550}}>
        <span style={{color:c.muted}}>{label}</span>
        <span style={{...mono, fontSize:26}}>0{index} <span style={{color:c.muted}}>/ 06</span></span>
      </div>
    </div>
    <div style={{...line(116), height:2}}>
      <div style={{height:3, background:c.blue, width:100*index/6+"%", marginTop:-2}}/>
    </div>
  </>;
}

export function Title({children, size = 75}: {children:ReactNode; size?:number}) {
  return <Enter distance={12} len={11} style={{...pos(154), fontSize:size, lineHeight:1.23,
    letterSpacing:-size*.038, fontWeight:680, whiteSpace:"nowrap"}}>{children}</Enter>;
}

export function Arrow({width=62, color=c.blue}: {width?:number; color?:string}) {
  return <svg width={width} height={36} viewBox={'0 0 '+width+' 36'} fill="none">
    <path d={'M1 18 H'+(width-3)+' m-15 -15 l15 15 -15 15'} stroke={color} strokeWidth="3.5"/>
  </svg>;
}

// Crop the 2880px source directly. Coordinates refer to a 720-unit-wide page.
export function Capture({name, x, y, w, alpha=1}: {
  name:"market"|"infra-v1"|"infra-v2"|"bounties"|"yuma";
  x:number; y:number; w:number; alpha?:number;
}) {
  const scale = 1744 / w;
  return <Img src={staticFile("captures/" + name + ".png")} style={{
    position:"absolute", width:720*scale, left:-x*scale, top:-y*scale, opacity:alpha,
  }}/>;
}

export function Window({top, height, children}: {top:number; height:number; children:ReactNode}) {
  return <div style={{...pos(top), width:1744, height, overflow:"hidden", background:c.bg,
    borderRadius:3, outline:"1px solid "+c.line}}>{children}</div>;
}
