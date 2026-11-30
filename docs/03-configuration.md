# Configuration

Every value can be passed as a command-line argument or an environment variable. Arguments take precedence.

| Variable | Required for | Default | Meaning |
|---|---|---|---|
| `PRESENTATION_DIR` | all stages | none | Folder containing your own prompter and slides |
| `POCKET_TTS_BIN` | narration | `pocket-tts` from PATH | Pocket TTS executable |
| `POCKET_VOICE` | narration | `marius` | Preset name, or path to your own WAV sample for cloning |
| `HF_TOKEN` | cloning only | none | Hugging Face token for the gated model |
| `FFMPEG` | tempo fit, video | `ffmpeg` from PATH | ffmpeg executable |
| `OBS_WS_PASSWORD` | OBS control | none | obs-websocket server password |

Copy `.env.example` to `.env` and fill only what you need. Export variables before running scripts; the scripts do not load `.env` automatically, so nothing is read from disk by accident.

## Prompter format

The prompter file is plain Markdown with one heading per slide:

```
## Slide <number> — <title> (<minutes>:<seconds>)
<your own paragraph for this slide>
---
```

Only the grammar is shown above. This repository does not include any example manuscript or prompter content. See [the format note](../examples/prompter-format.md).

## Paths

Prefer absolute paths in the manifest. Relative audio paths are resolved against the manifest directory. Slides and output are read from the arguments you pass, never from a hard-coded folder.
