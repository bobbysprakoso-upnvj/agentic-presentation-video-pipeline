#!/usr/bin/env python3
"""Insert one slide built from your own screenshots into a PPTX."""
import argparse
import shutil
from copy import deepcopy
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Inches, Pt

EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def make_image(views, dest, title, caption, count):
    imgs = sorted(p for p in views.iterdir() if p.suffix.lower() in EXTS)[:count]
    if len(imgs) < count:
        raise SystemExit(f"Need at least {count} images in {views}, found {len(imgs)}")
    canvas = Image.new("RGB", (2400, 1000), (245, 248, 252))
    d = ImageDraw.Draw(canvas)
    fb = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 44)
    fl = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
    fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    d.text((70, 40), title, font=fb, fill=(20, 40, 80))
    if caption:
        d.text((70, 100), caption, font=fs, fill=(70, 90, 120))
    x0, gap, w = 70, 55, 540
    centers = []
    for i, src in enumerate(imgs):
        x = x0 + i * (w + gap)
        im = Image.open(src).convert("RGB")
        h = int(im.height * w / im.width)
        y = 260 + (230 - h) // 2
        im = im.resize((w, h))
        canvas.paste(im, (x, y))
        d.rectangle([x - 3, y - 3, x + w + 3, y + h + 3], outline=(70, 120, 190), width=3)
        d.text((x, 200), f"{i + 1}  {src.stem}", font=fl, fill=(20, 40, 80))
        centers.append((x + w, x + w + gap, y + h // 2))
    for i in range(len(centers) - 1):
        a, b, y = centers[i]
        d.line([a + 8, y, b - 18, y], fill=(220, 70, 50), width=8)
        d.polygon([(b - 18, y - 14), (b + 2, y), (b - 18, y + 14)], fill=(220, 70, 50))
    canvas.save(dest)
    return dest


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--source", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--views-dir", required=True)
    ap.add_argument("--title", default="Workflow artifact")
    ap.add_argument("--caption", default="")
    ap.add_argument("--footer-text", default="")
    ap.add_argument("--insert-at", type=int, default=11)
    ap.add_argument("--count", type=int, default=4)
    a = ap.parse_args()

    prs = Presentation(str(a.source))
    template = prs.slides[min(9, len(prs.slides) - 1)]
    image = make_image(Path(a.views_dir).expanduser(), Path(a.output).with_name("artifact.png"),
                       a.title, a.caption, a.count)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = next((s for s in template.shapes
               if s.shape_type == MSO_SHAPE_TYPE.PICTURE and getattr(s, "image", None)), None)
    if bg is not None:
        slide.shapes.add_picture(BytesIO(bg.image.blob), 0, 0,
                                 width=prs.slide_width, height=prs.slide_height)
    box = slide.shapes.add_textbox(Inches(1.44), Inches(1.43), Inches(10.44), Inches(0.8))
    box.text_frame.paragraphs[0].add_run().text = a.title
    box.text_frame.paragraphs[0].runs[0].font.size = Pt(26)
    slide.shapes.add_picture(str(image), Inches(1.0), Inches(2.2), width=Inches(11.33))
    if a.footer_text:
        foot = slide.shapes.add_textbox(Inches(1.0), Inches(6.9), Inches(11.3), Inches(0.35))
        run = foot.text_frame.paragraphs[0].add_run()
        run.text = a.footer_text
        run.font.size = Pt(11)

    ids = prs.slides._sldIdLst
    new_id = ids[-1]
    ids.remove(new_id)
    ids.insert(max(0, min(a.insert_at - 1, len(ids))), new_id)
    prs.save(a.output)
    print("saved", a.output, "slides", len(prs.slides))


if __name__ == "__main__":
    main()
