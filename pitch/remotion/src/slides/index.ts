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
    id: "vision",
    number: 1,
    title: "Trusted Evaluation for Everyone",
    duration: SLIDE_01_DURATION,
    dark: true,
    component: Slide01Hook,
  },
  {
    id: "problem",
    number: 2,
    title: "When Benchmarks Fail",
    duration: SLIDE_02_DURATION,
    dark: true,
    component: Slide02Archive,
  },
  {
    id: "opportunity",
    number: 3,
    title: "Infinite Needs, Diverse Benchmarks",
    duration: SLIDE_03_DURATION,
    dark: true,
    component: Slide03Architecture,
  },
  {
    id: "subnet",
    number: 4,
    title: "Benchmark Integrity Subnet",
    duration: SLIDE_04_DURATION,
    dark: true,
    component: Slide04Incentives,
  },
  {
    id: "incentives",
    number: 5,
    title: "Reward Verified Contributions",
    duration: SLIDE_05_DURATION,
    dark: true,
    component: Slide05Arena,
  },
  {
    id: "mvp",
    number: 6,
    title: "Working MVP",
    duration: SLIDE_06_DURATION,
    dark: true,
    component: Slide06Value,
  },
  {
    id: "economy",
    number: 7,
    title: "The Benchmark Economy",
    duration: SLIDE_07_DURATION,
    dark: true,
    component: Slide07Boundaries,
  },
];
