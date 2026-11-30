# Installation on another computer

## Common prerequisites

- Python 3.11 or newer, with `pip`.
- `ffmpeg` on PATH, or set `FFMPEG` to the binary path.
- Pocket TTS binary from the official release.
- A Hugging Face account that has accepted access to the gated model `kyutai/pocket-tts`.
- `pdftoppm` from Poppler if you render slides from PDF.
- OBS Studio only if you need a virtual camera or recording.

## Python packages

```bash
python3 -m venv .venv
. .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install python-pptx pillow websocket-client
```

## Pocket TTS binary

Release `v4.0.1` publishes these binaries:

| Platform | Asset |
|---|---|
| Linux x86_64 | `pocket-tts-3.3.0-x86_64-unknown-linux-gnu.tar.gz` |
| Linux aarch64 | `pocket-tts-3.3.0-aarch64-unknown-linux-gnu.tar.gz` |
| macOS x86_64 | `pocket-tts-3.3.0-x86_64-apple-darwin.tar.gz` |
| macOS aarch64 | `pocket-tts-3.3.0-aarch64-apple-darwin.tar.gz` |
| Windows x86_64 | `pocket-tts-3.3.0-x86_64-pc-windows-msvc.zip` |

Download the matching asset and `SHA256SUMS` from the same release, verify the hash, extract it, and set:

```bash
export POCKET_TTS_BIN=/path/to/pocket-tts      # Windows: set POCKET_TTS_BIN=C:\path\to\pocket-tts.exe
```

There is no Windows aarch64 binary in that release. Check newer releases before concluding it is unavailable.

## Model access

Accept the model terms at https://huggingface.co/kyutai/pocket-tts, then either run `hf auth login` or set `HF_TOKEN` in the environment. The scripts never read a token from disk and never print it.

For preset voices, a token is not needed. For voice cloning with your own sample, the token is required.

## Verify the setup

```bash
"$POCKET_TTS_BIN" --help
ffmpeg -version
pdftoppm -v
python -c "import pptx, PIL; print('python deps ok')"
```
