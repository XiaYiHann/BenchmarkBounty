"""Decode, probe and extract the Black × Electric Blue deliverable."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from PIL import Image, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "render-work"
CHECKPOINTS = [
    ("01_motivation", 224),
    ("02_infra_v1", 341),
    ("03_infra_v2", 440),
    ("04_reversals", 559),
    ("05_market", 684),
    ("06_bounties", 788),
    ("07_certificate", 941),
    ("08_incentives_yuma", 1210),
    ("09_economy", 1540),
    ("10_finale", 1710),
]


def find_bin(name):
    for base in (WORK, ROOT):
        for path in base.glob("node_modules/@remotion/compositor-*/" + name):
            if os.access(path, os.X_OK):
                return str(path)
    exe = shutil.which(name)
    if not exe:
        raise FileNotFoundError(name)
    return exe


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def verify(video, out):
    probe, ffmpeg = find_bin("ffprobe"), find_bin("ffmpeg")
    env = os.environ.copy()
    env["DYLD_LIBRARY_PATH"] = str(Path(probe).parent) + os.pathsep + env.get("DYLD_LIBRARY_PATH", "")
    raw = subprocess.check_output([
        probe, "-v", "error", "-count_frames", "-show_format", "-show_streams",
        "-of", "json", video,
    ], env=env)
    meta = json.loads(raw)
    fmt = meta["format"]
    v, = [s for s in meta["streams"] if s["codec_type"] == "video"]
    a, = [s for s in meta["streams"] if s["codec_type"] == "audio"]
    require(float(fmt["duration"]) == float(v["duration"]) == 60, "Wrong duration")
    require((v["width"], v["height"]) == (1920,1080), "Not 1080p")
    require(v["r_frame_rate"] == v["avg_frame_rate"] == "30/1", "Not 30 fps")
    require(int(v["nb_frames"]) == int(v["nb_read_frames"]) == 1800, "Incomplete decode")
    require((v["codec_name"], v["pix_fmt"]) == ("h264", "yuv420p"), "Unexpected video stream")
    require((a["codec_name"], a["sample_rate"], a["channels"], a["channel_layout"]) ==
            ("aac", "48000", 2, "stereo"), "Unexpected audio stream")
    require(abs(float(a["duration"]) - 60) < .025, "Audio length mismatch")

    def extract(time, count, path):
        subprocess.run([ffmpeg, "-nostdin", "-v", "error", "-y", "-ss", f"{time:.6f}",
                        "-i", video, "-an", "-frames:v", str(count), path], check=True, env=env)

    out.mkdir(parents=True, exist_ok=True)
    frames = []
    with tempfile.TemporaryDirectory(dir=WORK) as tmp:
        stage = Path(tmp)
        for label, index in CHECKPOINTS:
            name = f"{label}_f{index:04d}.png"
            # Seek just inside the preceding frame to account for rounding.
            extract((index-.1)/30, 1, stage / name)
            with Image.open(stage / name) as image:
                require(image.size == (1920,1080), name)
                rgb = image.convert("RGB")
                corner = rgb.getpixel((12,12))
                require(max(abs(x-y) for x,y in zip(corner,(11,15,23))) < 8,
                        "Incorrect background in " + name)
                require(12 < ImageStat.Stat(rgb.convert("L")).mean[0] < 90,
                        "Empty or bright scene in " + name)
            frames.append(name)
        # Allow H.264 quantization changes, but no visible title movement.
        extract(56.5, 105, stage / "hold-%03d.png")
        end = sorted(stage.glob("hold-*.png"))
        require(len(end) == 105, "Short end card")
        # H.264 refresh frames re-quantize chroma edges even for identical
        # source frames. Check full-size luminance and local 4x4 patch means
        # so that movement confined to a small label also fails the check.
        def patches(im):
            return im.resize((480,270), Image.Resampling.BOX)

        with Image.open(end[0]) as reference:
            luminance = reference.convert("L")
            blocks = patches(luminance)
            maximum, max_luma, peak_patch = 0, 0, 0
            for path in end[1:]:
                with Image.open(path) as im:
                    delta = ImageStat.Stat(ImageChops.difference(reference, im))
                    maximum = max(maximum, *delta.mean)
                    y = im.convert("L")
                    error = ImageStat.Stat(ImageChops.difference(luminance, y))
                    max_luma = max(max_luma, error.mean[0])
                    peak_patch = max(peak_patch, ImageChops.difference(blocks, patches(y)).getextrema()[1])
        require(max_luma < .2 and peak_patch < 16, "Final 3.5 seconds are not stable")
        for name in frames:
            shutil.copyfile(stage / name, out / name)

    report = {
        "file": video.name, "size_bytes": video.stat().st_size,
        "size_mib": round(video.stat().st_size / 1048576, 2),
        "duration_sec": float(fmt["duration"]),
        "video": {k:v[k] for k in ("codec_name","pix_fmt","width","height","r_frame_rate",
                                    "avg_frame_rate","nb_frames","nb_read_frames")},
        "audio": {k:a[k] for k in ("codec_name","sample_rate","channels","channel_layout","duration")},
        "steady_end": {"checked_frames":105, "seconds":3.5, "max_channel_mae":round(maximum,6),
                       "max_luma_mae":round(max_luma,6), "max_4x4_luma_delta":peak_patch},
        "frames": frames,
    }
    summary = json.dumps(report, ensure_ascii=False, indent=2)
    (out/"ffprobe-summary.json").write_text(summary+"\n")
    print(summary)
    print("ALL TECHNICAL QA CHECKS PASSED.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("video", nargs="?", type=Path, default=ROOT/"Benchmark-Bounty.mp4")
    cli.add_argument("--out", type=Path, default=ROOT/"qa")
    args = cli.parse_args()
    verify(args.video.resolve(), args.out.resolve())
