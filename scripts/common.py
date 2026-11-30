"""Shared helpers for the pipeline scripts."""
import json
import subprocess
import wave
from pathlib import Path


def resolve(path, base):
    p = Path(path).expanduser()
    return p if p.is_absolute() else (Path(base).resolve().parent / p)


def load_manifest(path):
    p = Path(path).resolve()
    return p, json.loads(p.read_text(encoding="utf-8"))


def save_manifest(path, data):
    p = Path(path).resolve()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return p


def wav_duration(path):
    with wave.open(str(path), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def run(cmd, **kwargs):
    print("RUN", " ".join(str(c) for c in cmd), flush=True)
    return subprocess.run([str(c) for c in cmd], check=True, **kwargs)
