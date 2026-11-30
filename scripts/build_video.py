#!/usr/bin/env python3
"""Assemble a slide video from rendered PNGs and narration WAVs."""
import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import load_manifest, run

FFMPEG_DEFAULT = os.environ.get("FFMPEG", "ffmpeg")


def build_part(ffmpeg, img, aud, photo, out, fps):
    cmd = [ffmpeg, "-y", "-loglevel", "error", "-loop", "1",
           "-framerate", str(fps), "-i", img, "-i", aud]
    if photo:
        cmd += ["-loop", "1", "-i", photo]
        filt = ("[2:v]scale=300:-1[pic];"
                "[0:v][pic]overlay=main_w-overlay_w-30:main_h-overlay_h-30[v]")
        cmd += ["-filter_complex", filt, "-map", "[v]", "-map", "1:a"]
    else:
        cmd += ["-map", "0:v", "-map", "1:a"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-tune", "stillimage",
            "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
            "-ar", "48000", "-shortest", out]
    run(cmd)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--audio-dir", required=True)
    ap.add_argument("--slides-dir", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--narration-out", default=None)
    ap.add_argument("--photo", default=None)
    ap.add_argument("--parts-dir", default=None)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--ffmpeg", default=FFMPEG_DEFAULT)
    a = ap.parse_args()

    manifest, data = load_manifest(a.manifest)
    audio_dir = Path(a.audio_dir).expanduser().resolve()
    slides_dir = Path(a.slides_dir).expanduser().resolve()
    output = Path(a.output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    parts = Path(a.parts_dir).expanduser().resolve() if a.parts_dir else output.parent / "parts"
    parts.mkdir(parents=True, exist_ok=True)
    photo = str(Path(a.photo).expanduser().resolve()) if a.photo else None

    made = []
    wavs = []
    for s in data["slides"]:
        n = s["slide"]
        img = slides_dir / f"slide_{n:02d}.png"
        aud = audio_dir / f"slide_{n:02d}.wav"
        if not img.is_file() or not aud.is_file():
            raise SystemExit(f"Missing input for slide {n}: {img} / {aud}")
        part = parts / f"part_{n:02d}.mp4"
        build_part(a.ffmpeg, img, aud, photo, part, a.fps)
        made.append(part)
        wavs.append(aud)
        print(f"[{n:02d}] {part.stat().st_size} bytes", flush=True)

    concat = parts / "parts.txt"
    concat.write_text("".join(f"file '{p}'\n" for p in made), encoding="utf-8")
    run([a.ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
         "-i", concat, "-c", "copy", output])

    if a.narration_out:
        wavlist = parts / "wavs.txt"
        wavlist.write_text("".join(f"file '{p}'\n" for p in wavs), encoding="utf-8")
        full = Path(a.narration_out).expanduser().resolve()
        full.parent.mkdir(parents=True, exist_ok=True)
        run([a.ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0",
             "-i", wavlist, "-c", "copy", full])
        print("narration", full, full.stat().st_size)
    print("DONE", output, output.stat().st_size)


if __name__ == "__main__":
    main()
