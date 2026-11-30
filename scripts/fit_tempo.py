#!/usr/bin/env python3
"""Fit narration duration to a target with ffmpeg atempo and update the manifest."""
import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_manifest, run, save_manifest, wav_duration


def chain(factor):
    parts = []
    while factor > 2.0:
        parts.append(2.0)
        factor /= 2.0
    while factor < 0.5:
        parts.append(0.5)
        factor /= 0.5
    parts.append(round(factor, 6))
    return ",".join(f"atempo={f}" for f in parts)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--audio-dir", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--target-seconds", type=float, required=True)
    ap.add_argument("--pad-factor", type=float, default=1.0,
                    help="Extra speed factor to compensate still-image encoder padding")
    ap.add_argument("--out-manifest", default=None)
    ap.add_argument("--ffmpeg", default=os.environ.get("FFMPEG", "ffmpeg"))
    a = ap.parse_args()
    if a.target_seconds <= 0 or a.pad_factor <= 0:
        raise SystemExit("target-seconds and pad-factor must be positive")

    manifest_path, data = load_manifest(a.manifest)
    src_dir = Path(a.audio_dir).expanduser().resolve()
    out_dir = Path(a.out_dir).expanduser().resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    total = sum(wav_duration(src_dir / f"slide_{s['slide']:02d}.wav")
                for s in data["slides"])
    factor = (total / a.target_seconds) * a.pad_factor
    flt = chain(factor)
    print("current", round(total, 2), "factor", round(factor, 4), flt, flush=True)

    for s in data["slides"]:
        n = s["slide"]
        src = src_dir / f"slide_{n:02d}.wav"
        dst = out_dir / f"slide_{n:02d}.wav"
        run([a.ffmpeg, "-y", "-loglevel", "error", "-i", src,
             "-filter:a", flt, "-ar", "24000", "-ac", "1", dst])
        s["audio"] = str(dst)
        s["duration_s"] = round(wav_duration(dst), 2)
    new_total = sum(s["duration_s"] for s in data["slides"])
    data["total_duration_s"] = round(new_total, 2)
    data["speed_factor"] = round(data.get("speed_factor", 1.0) * factor, 4)
    target = a.out_manifest or str(manifest_path)
    save_manifest(target, data)
    print("audio total", round(new_total, 2), "manifest", target)


if __name__ == "__main__":
    main()
