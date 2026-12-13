import React from "react";
import { Easing, interpolate, spring } from "remotion";

export const FPS = 30;
export const WIDTH = 1920;
export const HEIGHT = 1080;

// Scheme A: Chutes SN64 Editorial Paper × Bittensor Official Monochrome
export const COLORS = {
  // Editorial Paper Polarity (Default for Evidence / Mechanism / Market Slides)
  paperBg: "#f3f0e8",
  paperCard: "#faf9f5",
  paperField: "#eae8df",
  paperBorder: "#c9c7bf",
  paperBorderStrong: "#9e9c93",
  paperInk: "#0e1621",
  paperSub: "#34414e",
  paperMuted: "#57616b",

  // Bittensor Official Monochrome Dark (Cover / Architecture / Arena / Finale)
  darkBg: "#111111",
  darkSurface: "#171717",
  darkField: "#1e1e1e",
  darkBorder: "#292929",
  darkBorderStrong: "#404040",
  darkInk: "#f2f2f2",
  darkSub: "#b0b0b0",
  darkMuted: "#7a7a7a",

  // Restrained Mineral & Single Cobalt Accents (Zero Neon, Zero Glow)
  inkAction: "#14212d",
  inkActionFg: "#f2f1ee",
  cobalt: "#204bda",
  cobaltLight: "#6f92ff",
  cobaltSoft: "#e4eafb",
  pass: "#256144",
  passLight: "#58b588",
  passSoft: "#e0ebe0",
  fail: "#9b362f",
  failLight: "#e36d64",
  failSoft: "#f8e8df",
  copper: "#895024",
  copperLight: "#d89c6a",
  copperSoft: "#f3eadb",
} as const;

export const FONTS = {
  sans: '"Inter", "PingFang SC", "Hiragino Sans GB", "Noto Sans SC", -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif',
  mono: '"IBM Plex Mono", "JetBrains Mono", "SF Mono", "Menlo", ui-monospace, monospace',
} as const;

export const SPRING_CRISP = {
  damping: 26,
  stiffness: 240,
  mass: 0.7,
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
      borderRadius: Math.max(2, Math.round(size * 0.08)),
      background: inverted ? COLORS.darkInk : COLORS.inkAction,
      color: inverted ? COLORS.darkBg : COLORS.inkActionFg,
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
  dark = false,
  sectionCode,
  sectionLabel,
  rightLabel,
  footerLeft,
  footerRight,
  children,
}) => {
  const bg = dark ? COLORS.darkBg : COLORS.paperBg;
  const fg = dark ? COLORS.darkInk : COLORS.paperInk;
  const borderCol = dark ? COLORS.darkBorder : COLORS.paperBorder;
  const strongBorder = dark ? COLORS.darkBorderStrong : COLORS.paperInk;
  const mutedCol = dark ? COLORS.darkMuted : COLORS.paperMuted;
  const accentCol = dark ? COLORS.darkInk : COLORS.paperInk;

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
      {/* Top Swiss Hairline Header Rail — Zero Glow, Zero Grid Clutter */}
      <div
        style={{
          position: "absolute",
          top: 36,
          left: 84,
          right: 84,
          height: 44,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          gap: 24,
          borderBottom: `1.5px solid ${strongBorder}`,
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
          <BrandMark size={28} inverted={dark} />
          <span
            style={{
              fontFamily: FONTS.mono,
              fontSize: 18,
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
              fontSize: 16,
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
            fontSize: 16,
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

      {/* Safe Content Stage */}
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

      {/* Bottom Factual Anchor Rail */}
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
            fontSize: 16,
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
              fontSize: 15,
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
}> = ({ progress, offsetY = 14, children, style }) => {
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
