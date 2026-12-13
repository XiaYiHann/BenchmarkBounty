import React from "react";
import { AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame } from "remotion";
import { COLORS, SCENE_MARKS, TOTAL_FRAMES } from "./design";
import { Act1Paradox } from "./scenes/Act1Paradox";
import { Act2BrandReveal } from "./scenes/Act2BrandReveal";
import { Act3ArchiveFunnel } from "./scenes/Act3ArchiveFunnel";
import { Act4ScoreShift } from "./scenes/Act4ScoreShift";
import { Act5BountyLedger } from "./scenes/Act5BountyLedger";
import { Act6ProofScope } from "./scenes/Act6ProofScope";
import { Act7Finale } from "./scenes/Act7Finale";

export const BenchmarkBountyVideo: React.FC = () => {
  const frame = useCurrentFrame();
  const progressPct = (frame / (TOTAL_FRAMES - 1)) * 100;

  // Determine whether current frame is on light paper polarity for subtle bottom progress hairline
  const isLight =
    (frame >= SCENE_MARKS.act3Start && frame < SCENE_MARKS.act4Start) ||
    (frame >= SCENE_MARKS.act5Start && frame < SCENE_MARKS.act6Start);

  return (
    <AbsoluteFill style={{ background: COLORS.forestDeep }}>
      {/* Original locally synthesized 120 BPM soundtrack + beat-locked UI foley */}
      <Audio src={staticFile("soundtrack.wav")} volume={1} />

      <Sequence
        from={SCENE_MARKS.act1Start}
        durationInFrames={SCENE_MARKS.act2Start - SCENE_MARKS.act1Start}
      >
        <Act1Paradox />
      </Sequence>

      <Sequence
        from={SCENE_MARKS.act2Start}
        durationInFrames={SCENE_MARKS.act3Start - SCENE_MARKS.act2Start}
      >
        <Act2BrandReveal />
      </Sequence>

      <Sequence
        from={SCENE_MARKS.act3Start}
        durationInFrames={SCENE_MARKS.act4Start - SCENE_MARKS.act3Start}
      >
        <Act3ArchiveFunnel />
      </Sequence>

      <Sequence
        from={SCENE_MARKS.act4Start}
        durationInFrames={SCENE_MARKS.act5Start - SCENE_MARKS.act4Start}
      >
        <Act4ScoreShift />
      </Sequence>

      <Sequence
        from={SCENE_MARKS.act5Start}
        durationInFrames={SCENE_MARKS.act6Start - SCENE_MARKS.act5Start}
      >
        <Act5BountyLedger />
      </Sequence>

      <Sequence
        from={SCENE_MARKS.act6Start}
        durationInFrames={SCENE_MARKS.act7Start - SCENE_MARKS.act6Start}
      >
        <Act6ProofScope />
      </Sequence>

      <Sequence
        from={SCENE_MARKS.act7Start}
        durationInFrames={SCENE_MARKS.end - SCENE_MARKS.act7Start}
      >
        <Act7Finale />
      </Sequence>

      {/* Precision 4px global timeline hairline */}
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          bottom: 0,
          height: 5,
          background: isLight
            ? "rgba(16, 58, 48, 0.1)"
            : "rgba(255, 255, 255, 0.08)",
          zIndex: 50,
          pointerEvents: "none",
        }}
      >
        <div
          style={{
            height: "100%",
            width: `${progressPct}%`,
            background: isLight ? COLORS.forestBrand : COLORS.lime,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
