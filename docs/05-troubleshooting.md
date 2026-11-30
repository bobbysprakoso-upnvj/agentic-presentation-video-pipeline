# Troubleshooting

| Symptom | Cause | Fix |
|---|---|---|
| Equations and tables overlap in rendered slides | Shape-based PPTX renderer cannot reproduce layout | Export to PDF and use `--pdf`; compare both renders |
| Final video silent | Player output routed elsewhere, or mono track not handled | Check the player's audio device; try a stereo copy: `ffmpeg -i in.mp4 -c:v copy -ac 2 out.mp4` |
| VLC logs VA-API frame errors | Hardware decode failing on an integrated GPU | Run VLC with `--avcodec-hw=none` |
| OBS camera missing in a meeting app | Site has not been granted camera permission | Allow camera permission, reload, then select the OBS camera in the site's device picker |
| TTS returns 403 | Gated model not accepted or token absent | Accept the model terms and set `HF_TOKEN` |
| Duration far from target | `atempo` factor outside range, or encoder padding | Check the computed factor; adjust `--pad-factor` slightly |
| Voice sounds wrong | Sample too short, noisy, or not actually passed as `--voice` | Use a clean 5-10 s sample, verify `POCKET_VOICE` points to it |
| Presenter photo appears twice | OBS inset still enabled while the video already has the baked-in photo | Disable the OBS inset and keep the baked-in copy, or vice versa |

## Useful checks

```bash
ffprobe -v error -show_entries format=duration -of default=nw=1 presentation.mp4
ffmpeg -i presentation.mp4 -af volumedetect -f null - 2>&1 | grep mean_volume
ffmpeg -ss 00:01:00 -i presentation.mp4 -frames:v 1 frame.png
```
