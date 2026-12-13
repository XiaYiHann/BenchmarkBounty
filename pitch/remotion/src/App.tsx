import React, { useCallback, useEffect, useRef, useState } from "react";
import { Player, Thumbnail, type PlayerRef } from "@remotion/player";
import { SLIDES } from "./slides";
import { DEMO_URL } from "./data";
import { FPS, HEIGHT, WIDTH } from "./theme";

function parseInitialSlide(): number {
  const raw = window.location.hash.replace(/^#/, "");
  const n = Number.parseInt(raw, 10);
  if (Number.isFinite(n) && n >= 1 && n <= SLIDES.length) {
    return n - 1;
  }
  return 0;
}

export const PrintDeck: React.FC = () => {
  useEffect(() => {
    let raf2 = 0;
    const raf1 = requestAnimationFrame(() => {
      raf2 = requestAnimationFrame(() => {
        document.documentElement.dataset.printReady = "true";
      });
    });
    return () => {
      cancelAnimationFrame(raf1);
      cancelAnimationFrame(raf2);
    };
  }, []);

  return (
    <main className="print-deck" data-mode="print">
      {SLIDES.map((slide) => (
        <section
          key={slide.id}
          className="print-slide"
          data-slide={String(slide.number)}
          data-slide-id={slide.id}
          data-slide-title={slide.title}
        >
          <Thumbnail
            component={slide.component}
            compositionWidth={WIDTH}
            compositionHeight={HEIGHT}
            durationInFrames={slide.duration}
            frameToDisplay={slide.duration - 1}
            fps={FPS}
            noSuspense
            style={{ width: 1280, height: 720 }}
          />
        </section>
      ))}
    </main>
  );
};

export const InteractiveDeck: React.FC = () => {
  const [index, setIndex] = useState<number>(parseInitialSlide);
  const [frameProgress, setFrameProgress] = useState<number>(0);
  const [nativeFullscreen, setNativeFullscreen] = useState<boolean>(false);
  const [windowFullscreen, setWindowFullscreen] = useState<boolean>(false);
  const [toast, setToast] = useState<string | null>(null);
  const playerRef = useRef<PlayerRef>(null);
  const toastTimerRef = useRef<number | null>(null);

  const isFullscreen = nativeFullscreen || windowFullscreen;
  const slide = SLIDES[index];

  const showToast = useCallback((msg: string) => {
    setToast(msg);
    if (toastTimerRef.current !== null) {
      window.clearTimeout(toastTimerRef.current);
    }
    toastTimerRef.current = window.setTimeout(() => {
      setToast(null);
      toastTimerRef.current = null;
    }, 2200);
  }, []);

  const goTo = useCallback((nextIndex: number) => {
    const clamped = Math.max(0, Math.min(SLIDES.length - 1, nextIndex));
    setIndex(clamped);
    setFrameProgress(0);
    const hash = `#${clamped + 1}`;
    if (window.location.hash !== hash) {
      try {
        window.history.replaceState(null, "", hash);
      } catch {
        // Ignore history restrictions under file:// in strict environments
      }
    }
  }, []);

  const replaySlide = useCallback(() => {
    const player = playerRef.current;
    if (!player) return;
    setFrameProgress(0);
    player.seekTo(0);
    player.play();
  }, []);

  const exitFullscreen = useCallback(() => {
    setWindowFullscreen(false);
    if (document.fullscreenElement) {
      document.exitFullscreen?.().catch(() => {});
    }
  }, []);

  const toggleFullscreen = useCallback(() => {
    if (document.fullscreenElement || windowFullscreen) {
      exitFullscreen();
      return;
    }
    const req = document.documentElement.requestFullscreen;
    if (typeof req !== "function") {
      setWindowFullscreen(true);
      showToast("已切换为窗口内满屏（按 F 或 Esc 退出）");
      return;
    }
    try {
      const result = req.call(document.documentElement);
      if (result && typeof result.then === "function") {
        result.catch(() => {
          setWindowFullscreen(true);
          showToast("已切换为窗口内满屏（按 F 或 Esc 退出）");
        });
      }
    } catch {
      setWindowFullscreen(true);
      showToast("已切换为窗口内满屏（按 F 或 Esc 退出）");
    }
  }, [exitFullscreen, showToast, windowFullscreen]);

  const openLiveDemo = useCallback(() => {
    window.open(DEMO_URL, "_blank", "noopener,noreferrer");
    showToast(`已打开本地实时演示：${DEMO_URL}`);
  }, [showToast]);

  // Track Remotion Player frame & ended state (auto-stops cleanly on last frame)
  useEffect(() => {
    const player = playerRef.current;
    if (!player) return;

    const maxFrame = Math.max(1, slide.duration - 1);
    const onFrameUpdate = (e: { detail: { frame: number } }) => {
      setFrameProgress(Math.min(1, e.detail.frame / maxFrame));
    };
    const onEnded = () => {
      setFrameProgress(1);
    };

    player.addEventListener("frameupdate", onFrameUpdate);
    player.addEventListener("ended", onEnded);

    return () => {
      player.removeEventListener("frameupdate", onFrameUpdate);
      player.removeEventListener("ended", onEnded);
    };
  }, [slide.id, slide.duration]);

  // Fullscreen listener
  useEffect(() => {
    const onFsChange = () => {
      const active = Boolean(document.fullscreenElement);
      setNativeFullscreen(active);
      if (active) {
        setWindowFullscreen(false);
      }
    };
    document.addEventListener("fullscreenchange", onFsChange);
    return () => document.removeEventListener("fullscreenchange", onFsChange);
  }, []);

  // Keyboard navigation
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      const target = e.target as HTMLElement | null;
      if (
        target &&
        (target.tagName === "INPUT" ||
          target.tagName === "TEXTAREA" ||
          target.isContentEditable)
      ) {
        return;
      }

      switch (e.key) {
        case "ArrowRight":
        case "PageDown":
          e.preventDefault();
          goTo(index + 1);
          break;
        case "ArrowLeft":
        case "PageUp":
          e.preventDefault();
          goTo(index - 1);
          break;
        case " ":
          e.preventDefault();
          goTo(e.shiftKey ? index - 1 : index + 1);
          break;
        case "Home":
          e.preventDefault();
          goTo(0);
          break;
        case "End":
          e.preventDefault();
          goTo(SLIDES.length - 1);
          break;
        case "r":
        case "R":
          e.preventDefault();
          replaySlide();
          break;
        case "f":
        case "F":
          e.preventDefault();
          toggleFullscreen();
          break;
        case "Escape":
          if (windowFullscreen) {
            e.preventDefault();
            exitFullscreen();
          }
          break;
        case "d":
        case "D":
          e.preventDefault();
          openLiveDemo();
          break;
        default:
          if (e.key >= "1" && e.key <= String(SLIDES.length)) {
            e.preventDefault();
            goTo(Number.parseInt(e.key, 10) - 1);
          }
          break;
      }
    };

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [exitFullscreen, goTo, index, openLiveDemo, replaySlide, toggleFullscreen, windowFullscreen]);

  // Cleanup toast timer
  useEffect(() => {
    return () => {
      if (toastTimerRef.current !== null) {
        window.clearTimeout(toastTimerRef.current);
      }
    };
  }, []);

  return (
    <div
      className={`deck-shell ${isFullscreen ? "is-fullscreen" : ""}`}
      data-mode="interactive"
    >
      <div
        className="deck-stage-wrap"
        data-slide={String(slide.number)}
        data-slide-id={slide.id}
        data-slide-title={slide.title}
      >
        <Player
          key={slide.id}
          ref={playerRef}
          component={slide.component}
          durationInFrames={slide.duration}
          fps={FPS}
          compositionWidth={WIDTH}
          compositionHeight={HEIGHT}
          autoPlay
          initiallyMuted
          loop={false}
          moveToBeginningWhenEnded={false}
          controls={false}
          showVolumeControls={false}
          clickToPlay={false}
          spaceKeyToPlayOrPause={false}
          acknowledgeRemotionLicense
          style={{ width: "100%", height: "100%" }}
        />

        <div className="deck-progress-track" aria-hidden="true">
          <div
            className="deck-progress-fill"
            style={{ width: `${Math.round(frameProgress * 100)}%` }}
          />
        </div>
      </div>

      <nav className="deck-hud" aria-label="演示导航">
        <div className="hud-group">
          <button
            type="button"
            className="hud-btn"
            onClick={() => goTo(index - 1)}
            disabled={index === 0}
            title="上一页 (←)"
          >
            ←
          </button>
          <span className="hud-counter">
            {String(slide.number).padStart(2, "0")} /{" "}
            {String(SLIDES.length).padStart(2, "0")}
          </span>
          <button
            type="button"
            className="hud-btn"
            onClick={() => goTo(index + 1)}
            disabled={index === SLIDES.length - 1}
            title="下一页 (→ / Space)"
          >
            →
          </button>
          <div className="hud-dots" role="tablist" aria-label="页码">
            {SLIDES.map((s, i) => (
              <button
                key={s.id}
                type="button"
                role="tab"
                aria-selected={i === index}
                aria-label={`第 ${s.number} 页：${s.title}`}
                className={`hud-dot ${i === index ? "active" : ""}`}
                onClick={() => goTo(i)}
              />
            ))}
          </div>
          <span className="hud-title">{slide.title}</span>
        </div>

        <div className="hud-group">
          <button
            type="button"
            className="hud-btn"
            onClick={replaySlide}
            title="重播本页动画 (R)"
          >
            重播 <span className="hud-kbd">R</span>
          </button>
          <button
            type="button"
            className="hud-btn"
            onClick={toggleFullscreen}
            title="切换全屏 (F)"
          >
            {isFullscreen ? "退出全屏" : "全屏"}{" "}
            <span className="hud-kbd">F</span>
          </button>
          <a
            className="hud-btn hud-btn-demo"
            href={DEMO_URL}
            target="_blank"
            rel="noopener noreferrer"
            onClick={() => showToast(`已打开本地实时演示：${DEMO_URL}`)}
            title={`打开本地演示 ${DEMO_URL} (D)`}
          >
            本地演示 <span className="hud-kbd">D</span>
          </a>
        </div>
      </nav>

      {toast && (
        <div className="hud-toast" role="status">
          {toast}
        </div>
      )}
    </div>
  );
};
