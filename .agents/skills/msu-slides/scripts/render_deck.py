"""Render every slide to PNG with macOS Quick Look, for a visual check.

Usage: python render_deck.py deck.pptx out_folder
Writes slide-01.png ... and sheet.png (a contact sheet). Quick Look has no Aptos font,
so the preview uses Arial, which is close in width. The deck itself is not changed.
"""
import re
import subprocess
import sys
import tempfile
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

SIZE = 1400
WORKERS = 4


def preview_copy(src, dst, slide_no):
    """Copy the deck with one slide moved first (Quick Look only draws the first)."""
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "ppt/presentation.xml":
                xml = data.decode("utf-8")
                ids = re.findall(r"<p:sldId [^>]*?/>", xml)
                picked = ids[slide_no]
                xml = xml.replace(picked, "", 1).replace("<p:sldIdLst>", "<p:sldIdLst>" + picked, 1)
                data = xml.encode("utf-8")
            elif item.filename.startswith("ppt/theme/"):
                data = re.sub(rb'typeface="Aptos[^"]*"( panose="[^"]*")?', b'typeface="Arial"', data)
            zout.writestr(item, data)


def slide_count(src):
    with zipfile.ZipFile(src) as z:
        return len(re.findall(r"<p:sldId ", z.read("ppt/presentation.xml").decode("utf-8")))


def contact_sheet(files, out):
    cols, w, h = 3, 640, 360
    sheet = Image.new("RGB", (cols * (w + 10), -(-len(files) // cols) * (h + 10)), "gray")
    for i, f in enumerate(files):
        with Image.open(f) as im:
            thumb = im.convert("RGB").resize((w, h))
        sheet.paste(thumb, ((i % cols) * (w + 10), (i // cols) * (h + 10)))
    sheet.save(out)


def draw(deck, out, tmp, i):
    name = f"slide-{i + 1:02d}"
    copy = Path(tmp) / f"{name}.pptx"
    preview_copy(deck, copy, i)
    subprocess.run(["qlmanage", "-t", "-s", str(SIZE), "-o", tmp, str(copy)],
                   capture_output=True, timeout=60)
    made = Path(tmp) / f"{name}.pptx.png"
    if not made.exists():
        sys.exit(f"Quick Look could not draw slide {i + 1}")
    target = out / f"{name}.png"
    target.write_bytes(made.read_bytes())
    return target


def main(deck, out):
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("slide-*.png"):
        old.unlink()
    with tempfile.TemporaryDirectory() as tmp, ThreadPoolExecutor(WORKERS) as pool:
        files = list(pool.map(lambda i: draw(deck, out, tmp, i), range(slide_count(deck))))
    contact_sheet(files, out / "sheet.png")
    print(f"Rendered {len(files)} slides to {out}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
