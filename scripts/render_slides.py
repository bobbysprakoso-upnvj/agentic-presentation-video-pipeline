#!/usr/bin/env python3
"""Render slide images from a PDF (preferred) or a PPTX (fallback)."""
import argparse
import shutil
import subprocess
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Emu

W, H = 1600, 900
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def px(v):
    return int(round(Emu(v).inches * 120))


def font(size_pt, bold=False):
    path = FONT_BOLD if bold else FONT_REG
    try:
        return ImageFont.truetype(path, max(10, int(size_pt * 120 / 72)))
    except Exception:
        return ImageFont.load_default()


def color_of(run):
    try:
        c = run.font.color
        if c and c.type is not None and c.rgb is not None:
            return tuple(c.rgb)
    except Exception:
        pass
    return (20, 20, 20)


def draw_shape(draw, canvas, sh, ox=0, oy=0):
    x, y = ox + px(sh.left), oy + px(sh.top)
    w, h = px(sh.width), px(sh.height)
    if sh.shape_type == MSO_SHAPE_TYPE.PICTURE:
        try:
            im = Image.open(BytesIO(sh.image.blob)).convert("RGBA").resize((max(1, w), max(1, h)))
            canvas.paste(im, (x, y), im)
        except Exception as exc:
            print("picture skipped:", exc)
        return
    if sh.shape_type == MSO_SHAPE_TYPE.GROUP:
        for child in sh.shapes:
            draw_shape(draw, canvas, child, x, y)
        return
    if not getattr(sh, "has_text_frame", False) or not sh.text_frame.text.strip():
        return
    try:
        if sh.fill.type is not None and sh.fill.type == 1 and sh.fill.fore_color.rgb:
            draw.rectangle([x, y, x + w, y + h], fill=tuple(sh.fill.fore_color.rgb))
    except Exception:
        pass
    for p in sh.text_frame.paragraphs:
        txt = "".join(r.text for r in p.runs)
        if not txt.strip():
            continue
        runs = [(r.text, r.font.size.pt if r.font.size else 18, bool(r.font.bold), color_of(r)) for r in p.runs]
        size = next((v for _, v, _, _ in runs if v), 18)
        bold = any(b for _, _, b, _ in runs)
        f = font(size, bold)
        draw.text((x + 6, y + 4), txt, font=f,
                  fill=next((c for _, _, _, c in runs if c != (20, 20, 20)), (20, 20, 20)))


def render_pdf(pdf, out, dpi, prefix):
    tmp = out / "_pdf"
    tmp.mkdir(parents=True, exist_ok=True)
    subprocess.run(["pdftoppm", "-png", "-r", str(dpi), str(pdf), str(tmp / prefix)], check=True)
    files = sorted(tmp.glob(prefix + "-*.png"))
    if not files:
        raise SystemExit("pdftoppm produced no images")
    for i, src in enumerate(files, 1):
        shutil.copy2(src, out / f"slide_{i:02d}.png")
    shutil.rmtree(tmp)
    return len(files)


def render_pptx(pptx, out):
    prs = Presentation(str(pptx))
    for i, slide in enumerate(prs.slides, 1):
        canvas = Image.new("RGB", (W, H), (255, 255, 255))
        draw = ImageDraw.Draw(canvas)
        for sh in slide.shapes:
            draw_shape(draw, canvas, sh)
        canvas.save(out / f"slide_{i:02d}.png")
    return len(prs.slides)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--pdf")
    ap.add_argument("--pptx")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--dpi", type=int, default=150)
    ap.add_argument("--prefix", default="p")
    a = ap.parse_args()
    if not a.pdf and not a.pptx:
        raise SystemExit("Provide --pdf or --pptx")
    out = Path(a.out_dir).expanduser().resolve()
    out.mkdir(parents=True, exist_ok=True)
    if a.pdf:
        n = render_pdf(a.pdf, out, a.dpi, a.prefix)
    else:
        n = render_pptx(a.pptx, out)
    print("rendered", n, "slides to", out)


if __name__ == "__main__":
    main()
