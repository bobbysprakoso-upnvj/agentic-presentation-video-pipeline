# Runbook

Run these commands from the repository root with your own content in `$PRESENTATION_DIR`.

## 1. Narration

```bash
python scripts/generate_narration.py \
  --prompter "$PRESENTATION_DIR/prompter.md" \
  --out-dir "$PRESENTATION_DIR/audio" \
  --manifest "$PRESENTATION_DIR/manifest.json"
```

For your own voice, point `POCKET_VOICE` at a clean WAV sample you are allowed to use and set `HF_TOKEN`.

## 2. Slides

Preferred path, from a PDF export:

```bash
python scripts/render_slides.py \
  --pdf "$PRESENTATION_DIR/slides.pdf" \
  --out-dir "$PRESENTATION_DIR/slides"
```

Fallback path, directly from a PPTX:

```bash
python scripts/render_slides.py \
  --pptx "$PRESENTATION_DIR/slides.pptx" \
  --out-dir "$PRESENTATION_DIR/slides_pptx"
```

Compare both renders if equations or tables look wrong. Use the PDF render for the final video when it is cleaner.

## 3. Optional artifact slide

```bash
python scripts/add_artifact_slide.py \
  --source "$PRESENTATION_DIR/deck.pptx" \
  --output "$PRESENTATION_DIR/deck_with_artifact.pptx" \
  --views-dir "$PRESENTATION_DIR/screenshots" \
  --title "Workflow artifact" --insert-at 11
```

`--views-dir` must contain your own images. The script selects the first four images in sorted order and lays them out left to right with arrows.

## 4. Fit duration

```bash
python scripts/fit_tempo.py \
  --manifest "$PRESENTATION_DIR/manifest.json" \
  --audio-dir "$PRESENTATION_DIR/audio" \
  --out-dir "$PRESENTATION_DIR/audio_fit" \
  --target-seconds 480 --pad-factor 1.03
```

The factor is computed as `total_duration / target_seconds`. `atempo` is chained in steps to stay inside ffmpeg's supported range. `--pad-factor` compensates for frame padding introduced by a still-image encoder; adjust it only if the final MP4 misses the target.

## 5. Build video

```bash
python scripts/build_video.py \
  --manifest "$PRESENTATION_DIR/manifest.json" \
  --audio-dir "$PRESENTATION_DIR/audio_fit" \
  --slides-dir "$PRESENTATION_DIR/slides" \
  --output "$PRESENTATION_DIR/presentation.mp4" \
  --narration-out "$PRESENTATION_DIR/narration_full.wav" \
  --photo "$PRESENTATION_DIR/portrait.png"
```

`--photo` is optional. When supplied, a scaled copy is placed in the lower-right corner of every frame. Omit it if you do not want a presenter inset.

## 6. Verify

- Read `total_duration_s` from the manifest and compare it with `ffprobe`.
- Check that the audio track is not silent by measuring its mean level.
- Extract a frame from a slide containing equations and one containing a table; read them visually.

## 7. Optional OBS

Create three scenes in OBS named with your own prefix, for example `TALK_CamWithSlides`, `TALK_VirtualCam` and `TALK_Record`. Enable the websocket server with a password, then:

```bash
export OBS_WS_PASSWORD=...
python scripts/obs_control.py --scene-prefix TALK status
python scripts/obs_control.py --scene-prefix TALK cam
python scripts/obs_control.py --scene-prefix TALK record
python scripts/obs_control.py --scene-prefix TALK stop
```

On Linux the virtual camera needs `v4l2loopback`. On Windows and macOS OBS installs its own virtual camera driver.
