#!/usr/bin/env python3
"""
QA verification script for promo/Benchmark-Bounty.mp4.
Locates ffprobe & ffmpeg from promo/node_modules/@remotion/compositor-* (fresh npm ci),
falls back to local promo/render-work/node_modules or system PATH, validates stream specs,
and extracts 10 keyframe snapshots into promo/qa/ for visual inspection.
"""
import glob
import json
import os
import shutil
import subprocess

PROMO_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VIDEO_PATH = os.path.join(PROMO_DIR, "Benchmark-Bounty.mp4")
QA_DIR = os.path.join(PROMO_DIR, "qa")


def find_bin(name: str) -> str:
    patterns = [
        os.path.join(PROMO_DIR, "node_modules", "@remotion", "compositor-*", name),
        os.path.join(PROMO_DIR, "render-work", "node_modules", "@remotion", "compositor-*", name),
    ]
    for pat in patterns:
        for m in glob.glob(pat):
            if os.access(m, os.X_OK):
                return m
    system_bin = shutil.which(name)
    if system_bin:
        return system_bin
    raise FileNotFoundError(
        f"Could not find {name} in promo/node_modules/@remotion/compositor-* or system PATH"
    )


def main():
    if not os.path.exists(VIDEO_PATH):
        raise SystemExit(f"Missing video: {VIDEO_PATH}")

    ffprobe = find_bin("ffprobe")
    ffmpeg = find_bin("ffmpeg")
    env = os.environ.copy()
    comp_dir = os.path.dirname(ffprobe)
    if "@remotion" in comp_dir:
        env["DYLD_LIBRARY_PATH"] = comp_dir + (
            ":" + env["DYLD_LIBRARY_PATH"] if env.get("DYLD_LIBRARY_PATH") else ""
        )
    os.makedirs(QA_DIR, exist_ok=True)

    probe_cmd = [
        ffprobe,
        "-v", "error",
        "-show_format",
        "-show_streams",
        "-of", "json",
        VIDEO_PATH,
    ]
    raw = subprocess.check_output(probe_cmd, text=True, env=env)
    meta = json.loads(raw)

    fmt = meta["format"]
    v_stream = next((s for s in meta["streams"] if s["codec_type"] == "video"), None)
    a_stream = next((s for s in meta["streams"] if s["codec_type"] == "audio"), None)

    summary = {
        "file": os.path.basename(VIDEO_PATH),
        "size_bytes": int(fmt["size"]),
        "size_mb": round(int(fmt["size"]) / (1024 * 1024), 2),
        "duration_sec": round(float(fmt["duration"]), 3),
        "bit_rate_kbps": round(int(fmt["bit_rate"]) / 1000.0, 1),
        "video": {
            "codec": v_stream["codec_name"],
            "profile": v_stream.get("profile"),
            "pix_fmt": v_stream["pix_fmt"],
            "width": v_stream["width"],
            "height": v_stream["height"],
            "r_frame_rate": v_stream["r_frame_rate"],
            "nb_frames": v_stream.get("nb_frames"),
        } if v_stream else None,
        "audio": {
            "codec": a_stream["codec_name"],
            "sample_rate": a_stream["sample_rate"],
            "channels": a_stream["channels"],
            "duration_sec": round(float(a_stream.get("duration", 0)), 3),
        } if a_stream else None,
    }

    with open(os.path.join(QA_DIR, "ffprobe-summary.json"), "w") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(json.dumps(summary, indent=2, ensure_ascii=False))

    checkpoints = [
        ("01_act1_diff_0of16", 105),
        ("01b_act1_flip_mid", 148),
        ("02_act1_verified_16of16", 195),
        ("03_act2_question", 272),
        ("04_act2_brand", 345),
        ("05_act3_funnel_84", 570),
        ("06_act4_score_shift", 755),
        ("07_act5_bounty_ledger", 1015),
        ("08_act6_proof_scope", 1185),
        ("09_act7_finale", 1365),
    ]

    for label, frame_idx in checkpoints:
        ts = frame_idx / 30.0
        out_png = os.path.join(QA_DIR, f"{label}_f{frame_idx:04d}.png")
        subprocess.check_call(
            [
                ffmpeg,
                "-y",
                "-ss", f"{ts:.3f}",
                "-i", VIDEO_PATH,
                "-frames:v", "1",
                "-q:v", "2",
                out_png,
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            env=env,
        )
    print(f"Extracted {len(checkpoints)} QA frames to {QA_DIR}")

    assert v_stream is not None, "Missing video stream"
    assert a_stream is not None, "Missing audio stream"
    assert v_stream["codec_name"] == "h264", f"Expected h264, got {v_stream['codec_name']}"
    assert v_stream["pix_fmt"] == "yuv420p", f"Expected yuv420p, got {v_stream['pix_fmt']}"
    assert v_stream["width"] == 1920 and v_stream["height"] == 1080
    assert v_stream["r_frame_rate"] == "30/1"
    assert 40.0 <= float(fmt["duration"]) <= 60.0
    print("ALL TECHNICAL QA CHECKS PASSED.")


if __name__ == "__main__":
    main()
