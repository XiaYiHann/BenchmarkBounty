import React from "react";
import {AbsoluteFill, Audio, Sequence, staticFile} from "remotion";
import {body, palette, TOTAL_FRAMES, Typefaces} from "./design";
import {Motivation, Evidence} from "./Motivation";
import {Protocol, Incentives} from "./Protocol";
import {Economy, Finale} from "./Economy";

const boundaries = [0, 270, 600, 960, 1320, 1590, TOTAL_FRAMES];

export function BenchmarkBountyVideo() {
  return <AbsoluteFill style={{background:palette.bg, color:palette.white, fontFamily:body,
      fontVariantNumeric:"tabular-nums", WebkitFontSmoothing:"antialiased"}}>
    <Typefaces/>
    <Audio src={staticFile("soundtrack.wav")}/>
    {[Motivation, Evidence, Protocol, Incentives, Economy, Finale].map((Scene,i) =>
      <Sequence key={i} name={Scene.name} from={boundaries[i]}
        durationInFrames={boundaries[i+1]-boundaries[i]}>
        <AbsoluteFill style={{left:88, width:1744}}><Scene/></AbsoluteFill>
      </Sequence>
    )}
  </AbsoluteFill>;
}
