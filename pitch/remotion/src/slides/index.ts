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
    title: "Trusted Evaluation for Everyone.",
    duration: SLIDE_01_DURATION,
    dark: true,
    component: Slide01Hook,
  },
  {
    id: "cases",
    number: 2,
    title: "实证：AI Infra 8/8 组反转与 MATH-500 84 条误拒",
    duration: SLIDE_02_DURATION,
    dark: false,
    component: Slide02Archive,
  },
  {
    id: "architecture",
    number: 3,
    title: "4 进程 Bittensor v11 子网与三任务开发链 Yuma 实证",
    duration: SLIDE_03_DURATION,
    dark: true,
    component: Slide03Architecture,
  },
  {
    id: "incentives",
    number: 4,
    title: "继承 Lium · Affine · Vanta：去重悬赏与双审同价",
    duration: SLIDE_04_DURATION,
    dark: false,
    component: Slide04Incentives,
  },
  {
    id: "criteria",
    number: 5,
    title: "量化认证门禁 · Qwen3-8B 留出复现 · 现场策略对战",
    duration: SLIDE_05_DURATION,
    dark: true,
    component: Slide05Arena,
  },
  {
    id: "positioning",
    number: 6,
    title: "对标 Bittensor 头部六子网与 AI 五层产业栈",
    duration: SLIDE_06_DURATION,
    dark: false,
    component: Slide06Value,
  },
  {
    id: "economics",
    number: 7,
    title: "Economic Value ∝ D × I × U 与演进路线",
    duration: SLIDE_07_DURATION,
    dark: true,
    component: Slide07Boundaries,
  },
];
