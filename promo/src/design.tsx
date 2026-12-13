import React from "react";
import { Easing, interpolate, spring } from "remotion";

export const FPS = 30;
export const WIDTH = 1920;
export const HEIGHT = 1080;
export const TOTAL_FRAMES = 1440; // 48.0s = 24 bars @ 120 BPM (60 frames/bar, 15 frames/beat)

export const SCENE_MARKS = {
  act1Start: 0,      // 00.0s - The Paradox: \frac vs \dfrac, 0/16 -> 16/16
  act2Start: 240,    // 08.0s - The Question & Brand Reveal
  act3Start: 390,    // 13.0s - Real Archive Funnel: 8,000 -> 5,709 -> 84 (50/23/11)
  act4Start: 630,    // 21.0s - Local Score Shift: 77.28% -> 78.75%
  act5Start: 810,    // 27.0s - Anti-Spam Bounty Mechanism: 70 / 0 / 0 / 15 / 15
  act6Start: 1050,   // 35.0s - Cryptographic Proof & Honest Boundaries
  act7Start: 1260,   // 42.0s - Memorable Brand Finale
  end: 1440,         // 48.0s
} as const;

export const COLORS = {
  // Brand Forest Polarity (from style.css)
  forestDeep: "#071c16",
  forestDark: "#0c2921",
  forestBrand: "#103a30",
  forestCard: "#134236",
  forestBorder: "#235c4b",
  forestMuted: "#7fa596",
  forestSub: "#c5dcd0",

  // Electric Lime Brand Accent (from style.css)
  lime: "#caff85",
  limeBright: "#d2ff7e",
  limeSoft: "#d2f797",
  limeDark: "#7ca82b",

  // Warm Alabaster Editorial Paper Polarity (from style.css)
  paperBg: "#f3f5ef",
  paperCard: "#ffffff",
  paperBorder: "#d5ddd2",
  paperInk: "#0e2b22",
  paperSub: "#4b6359",
  paperMuted: "#6c8077",
  paperTagBg: "#e2eddf",
  paperTagInk: "#23553c",

  // Semantic Audit Accents
  emerald: "#106743",
  emeraldMid: "#1f7a56",
  emeraldSoft: "#e2f1db",
  terracotta: "#d95626",
  terracottaDeep: "#aa491f",
  terracottaGlow: "#ff6b3d",
  terracottaSoft: "#fbe8de",
  amberSoft: "#fff0dc",
  amberBorder: "#e8c48e",
  white: "#f8fcf9",
} as const;

export const FONTS = {
  sans: '"PingFang SC", "Hiragino Sans GB", -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif',
  mono: '"SF Mono", "Menlo", ui-monospace, SFMono-Regular, monospace',
} as const;

export const SPRING_CRISP = {
  damping: 20,
  stiffness: 220,
  mass: 0.75,
};

export const SPRING_SNAPPY = {
  damping: 18,
  stiffness: 280,
  mass: 0.65,
};

export const SPRING_SMOOTH = {
  damping: 24,
  stiffness: 140,
  mass: 0.9,
};

export function clamp01(v: number): number {
  return Math.max(0, Math.min(1, v));
}

export function easeOutCubic(frame: number, start: number, end: number): number {
  return interpolate(frame, [start, end], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.out(Easing.cubic),
  });
}

export function easeInOutQuart(frame: number, start: number, end: number): number {
  return interpolate(frame, [start, end], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing: Easing.inOut(Easing.poly(4)),
  });
}

export function springProgress(
  frame: number,
  delay = 0,
  config = SPRING_CRISP
): number {
  return spring({
    frame: Math.max(0, frame - delay),
    fps: FPS,
    config,
  });
}

export const BrandLogoMark: React.FC<{
  size?: number;
  inverted?: boolean;
}> = ({ size = 54, inverted = false }) => (
  <div
    style={{
      width: size,
      height: size,
      borderRadius: Math.round(size * 0.22),
      background: inverted ? COLORS.limeBright : COLORS.forestBrand,
      color: inverted ? COLORS.forestDeep : COLORS.limeBright,
      border: inverted
        ? "none"
        : `1.5px solid rgba(202, 255, 133, 0.28)`,
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      fontFamily: FONTS.mono,
      fontWeight: 900,
      fontSize: Math.round(size * 0.44),
      letterSpacing: "-0.04em",
      boxShadow: inverted
        ? "0 12px 32px rgba(202, 255, 133, 0.22)"
        : "0 8px 24px rgba(7, 28, 22, 0.25)",
      flexShrink: 0,
    }}
  >
    B²
  </div>
);

export const GridBackdrop: React.FC<{
  dark?: boolean;
  frame: number;
}> = ({ dark = true, frame }) => {
  const driftX = (frame * 0.35) % 80;
  const lineColor = dark
    ? "rgba(202, 255, 133, 0.045)"
    : "rgba(16, 58, 48, 0.055)";
  return (
    <div
      style={{
        position: "absolute",
        inset: 0,
        overflow: "hidden",
        pointerEvents: "none",
      }}
    >
      <div
        style={{
          position: "absolute",
          inset: -80,
          backgroundImage: `linear-gradient(to right, ${lineColor} 1px, transparent 1px), linear-gradient(to bottom, ${lineColor} 1px, transparent 1px)`,
          backgroundSize: "80px 80px",
          transform: `translate3d(${-driftX}px, 0, 0)`,
        }}
      />
      {dark ? (
        <div
          style={{
            position: "absolute",
            inset: 0,
            background:
              "radial-gradient(ellipse 70% 60% at 50% 35%, rgba(28, 102, 78, 0.26) 0%, rgba(7, 28, 22, 0) 70%)",
          }}
        />
      ) : (
        <div
          style={{
            position: "absolute",
            inset: 0,
            background:
              "radial-gradient(ellipse 75% 65% at 50% 0%, rgba(210, 247, 151, 0.22) 0%, rgba(243, 245, 239, 0) 68%)",
          }}
        />
      )}
    </div>
  );
};

export const TopTelemetryBar: React.FC<{
  dark?: boolean;
  sectionCode: string;
  sectionLabel: string;
  rightLabel: string;
  opacity?: number;
}> = ({ dark = true, sectionCode, sectionLabel, rightLabel, opacity = 1 }) => {
  const borderCol = dark
    ? "rgba(202, 255, 133, 0.14)"
    : "rgba(16, 58, 48, 0.12)";
  const textCol = dark ? COLORS.forestMuted : COLORS.paperMuted;
  const accentCol = dark ? COLORS.lime : COLORS.emerald;
  return (
    <div
      style={{
        position: "absolute",
        top: 44,
        left: 88,
        right: 88,
        display: "flex",
        justifyContent: "space-between",
        alignItems: "center",
        paddingBottom: 18,
        borderBottom: `1px solid ${borderCol}`,
        opacity,
        zIndex: 10,
      }}
    >
      <div style={{ display: "flex", alignItems: "center", gap: 16 }}>
        <div
          style={{
            fontFamily: FONTS.mono,
            fontSize: 20,
            fontWeight: 700,
            color: accentCol,
            letterSpacing: "0.1em",
          }}
        >
          {sectionCode}
        </div>
        <div
          style={{
            width: 1,
            height: 18,
            background: borderCol,
          }}
        />
        <div
          style={{
            fontFamily: FONTS.mono,
            fontSize: 20,
            fontWeight: 600,
            color: textCol,
            letterSpacing: "0.08em",
            textTransform: "uppercase",
          }}
        >
          {sectionLabel}
        </div>
      </div>
      <div
        style={{
          fontFamily: FONTS.mono,
          fontSize: 19,
          fontWeight: 600,
          color: textCol,
          letterSpacing: "0.05em",
        }}
      >
        {rightLabel}
      </div>
    </div>
  );
};

export const MaskedReveal: React.FC<{
  progress: number;
  offsetY?: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({ progress, offsetY = 56, children, style }) => {
  const p = clamp01(progress);
  return (
    <div style={{ overflow: "hidden", ...style }}>
      <div
        style={{
          transform: `translate3d(0, ${(1 - p) * offsetY}px, 0)`,
          opacity: interpolate(p, [0, 0.45, 1], [0, 0.9, 1]),
        }}
      >
        {children}
      </div>
    </div>
  );
};
