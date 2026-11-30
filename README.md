# Agentic Presentation Video Pipeline

Build a narrated slide video from **your own** slides and **your own** voice sample, using local text-to-speech and ffmpeg. The workflow is designed for agentic execution: every stage writes a small JSON manifest that the next stage reads.

This repository contains **no manuscript, no prompter text, no slides, no voice sample, and no rendered media**. You supply all content. Nothing here is tied to a particular paper or presenter.

## What it does

```mermaid
flowchart LR
  A[Your slide text] --> B[Per-slide narration WAV]
  B --> C[JSON manifest: slide, audio, duration]
  D[Your slides: PPTX or PDF] --> E[Slide PNGs]
  C --> F[Optional tempo fit]
  F --> G[Per-slide MP4 with optional presenter inset]
  E --> G
  G --> H[Final MP4 + full narration WAV]
```

Optional: OBS virtual camera and recording for live presentation. OBS is not used to assemble the final video.

## When to use

- You need a deterministic, reproducible slide video that an agent can regenerate from text.
- You want a short voice-cloned narration without a cloud TTS service.
- You need the result on a machine without a GPU.

Not suitable when you need lip-sync, a real speaker on camera, or a fully automatic slide design.

## Quick start

```bash
python3 -m venv .venv && . .venv/bin/activate
pip install python-pptx pillow websocket-client
cp .env.example .env
# Fill in POCKET_TTS_BIN, POCKET_VOICE and, for cloning, HF_TOKEN
export PRESENTATION_DIR=./work
```

Put your own `prompter.md` and slides in `$PRESENTATION_DIR`, then:

```bash
python scripts/generate_narration.py --prompter "$PRESENTATION_DIR/prompter.md" \
  --out-dir "$PRESENTATION_DIR/audio" --manifest "$PRESENTATION_DIR/manifest.json"
python scripts/render_slides.py --pdf "$PRESENTATION_DIR/slides.pdf" \
  --out-dir "$PRESENTATION_DIR/slides"
python scripts/fit_tempo.py --manifest "$PRESENTATION_DIR/manifest.json" \
  --audio-dir "$PRESENTATION_DIR/audio" --out-dir "$PRESENTATION_DIR/audio_fit" \
  --target-seconds 480
python scripts/build_video.py --manifest "$PRESENTATION_DIR/manifest.json" \
  --audio-dir "$PRESENTATION_DIR/audio_fit" --slides-dir "$PRESENTATION_DIR/slides" \
  --output "$PRESENTATION_DIR/presentation.mp4"
```

See [the runbook](docs/04-runbook.md) for every argument and [installation](docs/02-install.md) for other operating systems.

## Layout

```
docs/            architecture, install, config, runbook, troubleshooting, safety
examples/        format grammar only, no example manuscript
scripts/         parameterised stages
.env.example     environment variable names, all values empty
```

## Safety

Voice cloning requires the speaker's consent. Never publish a voice sample, presenter photo, or manuscript that you do not own. Keep tokens in your environment, never in a commit. See [safety](docs/06-safety.md).

## Licence

Code: MIT. Documentation: CC BY 4.0. Third-party notices: [NOTICE.md](NOTICE.md).
