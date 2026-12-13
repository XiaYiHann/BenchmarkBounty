import React from "react";
import { Composition } from "remotion";
import { BenchmarkBountyVideo } from "./BenchmarkBountyVideo";
import { FPS, HEIGHT, TOTAL_FRAMES, WIDTH } from "./design";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="BenchmarkBounty"
      component={BenchmarkBountyVideo}
      durationInFrames={TOTAL_FRAMES}
      fps={FPS}
      width={WIDTH}
      height={HEIGHT}
    />
  );
};
