# Architecture

The pipeline is a chain of small stages. Each stage reads and writes a JSON manifest so a human or an agent can resume at any point.

## Stages

1. **Slide text** — the operator writes a prompter file with one section per slide. Only the format is defined here; no text is supplied.
2. **Narration** — `generate_narration.py` produces one WAV per slide with Pocket TTS and writes `manifest.json`.
3. **Slides as images** — `render_slides.py` renders a PDF with `pdftoppm` or a PPTX with python-pptx.
4. **Tempo fit** — `fit_tempo.py` applies ffmpeg `atempo` so total audio duration approaches a target.
5. **Video assembly** — `build_video.py` encodes one MP4 per slide (still image + its audio + optional presenter inset), then concatenates them into a final MP4. It also writes a narration-only WAV for live playback.
6. **Optional artifact slide** — `add_artifact_slide.py` inserts one slide made from your own screenshots into a PPTX.
7. **Optional live delivery** — OBS virtual camera and recording. OBS is not part of the final render.

## Manifest contract

```json
{
  "total_duration_s": 0.0,
  "speed_factor": 1.0,
  "slides": [
    {"slide": 1, "title": "Title", "audio": "slide_01.wav", "duration_s": 0.0}
  ]
}
```

Rules:

- `slide` numbers start at 1 and must be contiguous.
- `audio` paths are resolved relative to the manifest file when not absolute.
- `duration_s` is recomputed at every stage that rewrites audio.
- Stages must preserve unknown keys in the manifest so the format can grow.

## Why PDF rendering is preferred

A PPTX renderer built on shape extraction can misplace equations, grouped objects and tables. Rendering a PDF exported from the same deck keeps the visual layout intact. If a slide looks broken, export to PDF and render that instead. Keep both renderers so the agent can fall back.

## Why manifests matter

A manifest makes the pipeline inspectable: an agent can check duration, detect a missing slide, and resume from the failing stage without regenerating everything.
