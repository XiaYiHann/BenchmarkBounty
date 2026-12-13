import React from "react";
import { Easing, interpolate, spring } from "remotion";

export const FPS = 30;
export const WIDTH = 1920;
export const HEIGHT = 1080;

// Brand palette tokens (forest green, bright lime, warm alabaster paper)
export const COLORS = {
  // Brand Forest Polarity
  forestDeep: "#071c16",
  forestDark: "#0c2921",
  forestBrand: "#103a30",
  forestCard: "#134236",
  forestBorder: "#235c4b",
  forestMuted: "#7fa596",
  forestSub: "#c5dcd0",

  // Electric Lime Accent
  lime: "#caff85",
  limeBright: "#d2ff7e",
  limeSoft: "#d2f797",
  limeDark: "#7ca82b",

  // Warm Alabaster Paper Polarity
  paperBg: "#f3f5ef",
  paperCard: "#ffffff",
  paperBorder: "#d5ddd2",
  paperLine: "#e4e7df",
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
  sans: '"PingFang SC", "Hiragino Sans GB", "Noto Sans SC", -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif',
  mono: '"SF Mono", "Menlo", ui-monospace, SFMono-Regular, monospace',
} as const;

export const SPRING_CRISP = {
  damping: 22,
  stiffness: 220,
  mass: 0.75,
};

export const SPRING_SMOOTH = {
  damping: 26,
  stiffness: 160,
  mass: 0.85,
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

export function springProgress(
  frame: number,
  delay = 0,
  config = SPRING_CRISP
): number {
  if (frame <= delay) return 0;
  return clamp01(
    spring({
      frame: frame - delay,
      fps: FPS,
      config,
    })
  );
}

export const BrandMark: React.FC<{
  size?: number;
  inverted?: boolean;
}> = ({ size = 44, inverted = false }) => (
  <div
    style={{
      width: size,
      height: size,
      borderRadius: Math.round(size * 0.22),
      background: inverted ? COLORS.limeBright : COLORS.forestBrand,
      color: inverted ? COLORS.forestDeep : COLORS.limeBright,
      border: inverted ? "none" : "1.5px solid rgba(202, 255, 133, 0.3)",
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
      fontFamily: FONTS.mono,
      fontWeight: 900,
      fontSize: Math.round(size * 0.44),
      letterSpacing: "-0.04em",
      flexShrink: 0,
    }}
  >
    B²
  </div>
);

export const SlideFrame: React.FC<{
  dark?: boolean;
  sectionCode: string;
  sectionLabel: string;
  rightLabel: string;
  footerLeft?: string;
  footerRight?: string;
  children: React.ReactNode;
}> = ({
  dark = true,
  sectionCode,
  sectionLabel,
  rightLabel,
  footerLeft,
  footerRight,
  children,
}) => {
  const bg = dark ? COLORS.forestDeep : COLORS.paperBg;
  const fg = dark ? COLORS.white : COLORS.paperInk;
  const gridLine = dark
    ? "rgba(202, 255, 133, 0.042)"
    : "rgba(16, 58, 48, 0.048)";
  const borderCol = dark
    ? "rgba(202, 255, 133, 0.16)"
    : "rgba(16, 58, 48, 0.14)";
  const mutedCol = dark ? COLORS.forestMuted : COLORS.paperMuted;
  const accentCol = dark ? COLORS.lime : COLORS.emerald;

  return (
    <div
      style={{
        position: "relative",
        width: WIDTH,
        height: HEIGHT,
        background: bg,
        color: fg,
        fontFamily: FONTS.sans,
        overflow: "hidden",
        boxSizing: "border-box",
      }}
    >
      {/* Subtle architectural grid */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          backgroundImage: `linear-gradient(to right, ${gridLine} 1px, transparent 1px), linear-gradient(to bottom, ${gridLine} 1px, transparent 1px)`,
          backgroundSize: "80px 80px",
          pointerEvents: "none",
        }}
      />
      {/* Directional ambient wash */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: dark
            ? "radial-gradient(ellipse 68% 58% at 78% 18%, rgba(28, 102, 78, 0.28) 0%, rgba(7, 28, 22, 0) 70%)"
            : "radial-gradient(ellipse 72% 55% at 85% 0%, rgba(210, 247, 151, 0.24) 0%, rgba(243, 245, 239, 0) 68%)",
          pointerEvents: "none",
        }}
      />

      {/* Top telemetry rail */}
      <div
        style={{
          position: "absolute",
          top: 38,
          left: 84,
          right: 84,
          height: 44,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          gap: 24,
          borderBottom: `1px solid ${borderCol}`,
          paddingBottom: 12,
          zIndex: 4,
        }}
      >
        <div
          style={{
            display: "flex",
            alignItems: "center",
            gap: 16,
            minWidth: 0,
          }}
        >
          <BrandMark size={30} inverted={dark} />
          <span
            style={{
              fontFamily: FONTS.mono,
              fontSize: 19,
              fontWeight: 800,
              color: accentCol,
              letterSpacing: "0.08em",
              whiteSpace: "nowrap",
            }}
          >
            {sectionCode}
          </span>
          <span
            style={{
              width: 1,
              height: 16,
              background: borderCol,
              flexShrink: 0,
            }}
          />
          <span
            style={{
              fontFamily: FONTS.mono,
              fontSize: 18,
              fontWeight: 600,
              color: mutedCol,
              letterSpacing: "0.07em",
              textTransform: "uppercase",
              whiteSpace: "nowrap",
              overflow: "hidden",
              textOverflow: "ellipsis",
            }}
          >
            {sectionLabel}
          </span>
        </div>
        <div
          style={{
            fontFamily: FONTS.mono,
            fontSize: 18,
            fontWeight: 600,
            color: mutedCol,
            letterSpacing: "0.04em",
            flexShrink: 0,
            whiteSpace: "nowrap",
          }}
        >
          {rightLabel}
        </div>
      </div>

      {/* Safe content stage */}
      <div
        style={{
          position: "absolute",
          top: 104,
          left: 84,
          right: 84,
          bottom: 84,
          overflow: "hidden",
          zIndex: 3,
        }}
      >
        {children}
      </div>

      {/* Bottom factual anchor rail */}
      {(footerLeft || footerRight) && (
        <div
          style={{
            position: "absolute",
            left: 84,
            right: 84,
            bottom: 24,
            height: 40,
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 32,
            borderTop: `1px solid ${borderCol}`,
            paddingTop: 10,
            fontSize: 17,
            lineHeight: 1.2,
            color: mutedCol,
            zIndex: 4,
          }}
        >
          <span
            style={{
              minWidth: 0,
              whiteSpace: "nowrap",
              overflow: "hidden",
              textOverflow: "ellipsis",
            }}
          >
            {footerLeft ?? ""}
          </span>
          <span
            style={{
              fontFamily: FONTS.mono,
              fontSize: 16,
              flexShrink: 0,
              whiteSpace: "nowrap",
            }}
          >
            {footerRight ?? ""}
          </span>
        </div>
      )}
    </div>
  );
};

export const Reveal: React.FC<{
  progress: number;
  offsetY?: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({ progress, offsetY = 26, children, style }) => {
  const p = clamp01(progress);
  return (
    <div
      style={{
        transform: `translate3d(0, ${(1 - p) * offsetY}px, 0)`,
        opacity: p,
        ...style,
      }}
    >
      {children}
    </div>
  );
};
