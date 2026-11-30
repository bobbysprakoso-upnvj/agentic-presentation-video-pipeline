#!/usr/bin/env python3
"""Generate one narration WAV per slide with Pocket TTS and write a manifest."""
import argparse
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import run, save_manifest, wav_duration

HEADING = re.compile(r"^## Slide (\d+) — (.+?)\s*\((\d+):(\d+)\)\s*$", re.M)


def parse_prompter(path):
    text = Path(path).read_text(encoding="utf-8")
    parts = HEADING.split(text)
    slides = []
    for i in range(1, len(parts), 5):
        num, title, mm, ss, body = int(parts[i]), parts[i + 1], parts[i + 2], parts[i + 3], parts[i + 4]
        body = body.split("---")[0].strip()
        body = re.sub(r"\*+", "", body)
        body = re.sub(r"\s+", " ", body)
        if not body:
            raise SystemExit(f"Slide {num} has no text")
        slides.append({"slide": num, "title": title.strip(),
                       "budget": f"{mm}:{ss}", "text": body})
    expected = list(range(1, len(slides) + 1))
    actual = [s["slide"] for s in slides]
    if not slides or actual != expected:
        raise SystemExit(f"Slide numbers must be contiguous from 1; got {actual}")
    return slides


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--prompter", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--tts-bin", default=os.environ.get("POCKET_TTS_BIN", "pocket-tts"))
    ap.add_argument("--voice", default=os.environ.get("POCKET_VOICE", "marius"))
    a = ap.parse_args()

    out = Path(a.out_dir).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    slides = parse_prompter(a.prompter)
    manifest_slides = []
    for s in slides:
        wav = out / f"slide_{s['slide']:02d}.wav"
        cmd = [a.tts_bin, "generate", "--voice", a.voice,
               "--text", s["text"], "--output-path", str(wav)]
        run(cmd)
        manifest_slides.append({"slide": s["slide"], "title": s["title"],
                                "budget": s["budget"], "audio": str(wav),
                                "duration_s": round(wav_duration(wav), 2)})
        print(f"[{s['slide']:02d}] {wav_duration(wav):.1f}s", flush=True)
    total = sum(s["duration_s"] for s in manifest_slides)
    p = save_manifest(a.manifest, {"total_duration_s": round(total, 2),
                                   "speed_factor": 1.0, "slides": manifest_slides})
    print("manifest", p, "total", round(total, 2), "s")


if __name__ == "__main__":
    main()
