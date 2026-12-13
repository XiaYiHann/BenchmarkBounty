import React from "react";
import { Slide01Hook, SLIDE_01_DURATION } from "./Slide01Hook";
import { Slide02Archive, SLIDE_02_DURATION } from "./Slide02Archive";
import { Slide03Architecture, SLIDE_03_DURATION } from "./Slide03Architecture";
import { Slide04Incentives, SLIDE_04_DURATION } from "./Slide04Incentives";
import { Slide05Arena, SLIDE_05_DURATION } from "./Slide05Arena";
import { Slide06Value, SLIDE_06_DURATION } from "./Slide06Value";
import { Slide07Boundaries, SLIDE_07_DURATION } from "./Slide07Boundaries";

export interface SlideDef {
  id: string;
  number: number;
  title: string;
  duration: number;
  dark: boolean;
  component: React.FC;
}

export const SLIDES: SlideDef[] = [
  {
    id: "hook",
    number: 1,
    title: "Who benchmarks the benchmarks?",
    duration: SLIDE_01_DURATION,
    dark: true,
    component: Slide01Hook,
  },
  {
    id: "archive",
    number: 2,
    title: "5,709 份数值回答，84 条判定改变",
    duration: SLIDE_02_DURATION,
    dark: false,
    component: Slide02Archive,
  },
  {
    id: "architecture",
    number: 3,
    title: "把签名证据交给验证者复算",
    duration: SLIDE_03_DURATION,
    dark: true,
    component: Slide03Architecture,
  },
  {
    id: "incentives",
    number: 4,
    title: "同一根因只奖一次，两轮复核各有报酬",
    duration: SLIDE_04_DURATION,
    dark: false,
    component: Slide04Incentives,
  },
  {
    id: "arena",
    number: 5,
    title: "同样提交 12 条，策略对比与现场对战",
    duration: SLIDE_05_DURATION,
    dark: true,
    component: Slide05Arena,
  },
  {
    id: "value",
    number: 6,
    title: "客户买到逐条可查的评分报告",
    duration: SLIDE_06_DURATION,
    dark: false,
    component: Slide06Value,
  },
  {
    id: "holdout",
    number: 7,
    title: "换一批新题，仍有 16 份等值答案被漏掉",
    duration: SLIDE_07_DURATION,
    dark: true,
    component: Slide07Boundaries,
  },
];
