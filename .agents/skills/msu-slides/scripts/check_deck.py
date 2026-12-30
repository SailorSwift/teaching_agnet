"""Check a .pptx against the MSU brand and course slide rules.

Usage: python check_deck.py deck.pptx
Exit code 1 if anything must be fixed. Works on old decks too.
"""
import re
import sys
import zipfile

from pptx import Presentation
from pptx.enum.dml import MSO_THEME_COLOR as TC
from pptx.enum.shapes import MSO_SHAPE_TYPE as ST

BRAND_HEX = {"162960", "162860", "F4B425", "F3B324", "FADA92", "0D2C6C", "FEBE10", "FFD990",
             "003F7F", "4471C3", "585858", "44546A", "E7E6E6", "F2F4F9", "FFFFFF", "000000"}
GOLDS = {"F4B425", "F3B324", "FADA92", "FEBE10", "FFD990"}
FONTS = {"Aptos", "Aptos Display", "Arial", "Cambria Math", "Franklin Gothic Book",
         "Franklin Gothic Medium", "Franklin Gothic Demi"}
LEFTOVER = re.compile(r"lorem|ipsum|\bTODO\b|\bTBD\b|Insert Subtitle|Click to (add|edit)|XXX", re.I)
MIN_PT = 14


def walk(shapes):
    for shape in shapes:
        yield shape
        if shape.shape_type == ST.GROUP:
            yield from walk(shape.shapes)


def runs(shape):
    frames = [shape.text_frame] if shape.has_text_frame else []
    if getattr(shape, "has_table", False) and shape.has_table:
        frames += [c.text_frame for row in shape.table.rows for c in row.cells]
    for frame in frames:
        for para in frame.paragraphs:
            yield from para.runs


def is_footer(shape):
    kind = shape._element.xpath(".//p:ph/@type")
    return bool(kind) and kind[0] in ("ftr", "sldNum", "dt")


def is_white(slide):
    """True for the template's white theme, or a master with a plain white background."""
    master = slide.slide_layout.slide_master
    return not master._element.xpath(".//p:bg//a:blip") and "003F7F" in master._element.xml


def check_slide(n, slide, errors, warnings):
    title = slide.shapes.title
    if title is None or not title.text_frame.text.strip():
        errors.append(f"Slide {n}: no title (screen readers need one)")
    has_logo = False
    for shape in walk(slide.shapes):
        props = shape._element.xpath(".//p:cNvPr")[0]
        alt = props.get("descr", "")
        has_logo |= "logo" in (shape.name + alt).lower()
        visual = shape.shape_type in (ST.PICTURE, ST.CHART, ST.TABLE) or getattr(shape, "has_chart", False)
        if visual and not alt and "Shade" not in shape.name:
            errors.append(f"Slide {n}: '{shape.name}' has no alt text")
        if re.search(r"bobcat|champ\b|athletic", shape.name + " " + alt, re.I):
            errors.append(f"Slide {n}: '{shape.name}' looks like an athletics mark (not allowed)")
        for color in set(re.findall(r'srgbClr val="([0-9A-Fa-f]{6})"', shape._element.xml)):
            if color.upper() not in BRAND_HEX:
                warnings.append(f"Slide {n}: '{shape.name}' uses off-brand color {color}")
        check_runs(n, slide, shape, errors, warnings)
    if not has_logo and slide.slide_layout.name != "Section Header":
        errors.append(f"Slide {n}: no MSU logo")
    if not (slide.has_notes_slide and slide.notes_slide.notes_text_frame.text.strip()):
        warnings.append(f"Slide {n}: no speaker notes")


def check_runs(n, slide, shape, errors, warnings):
    for run in runs(shape):
        if LEFTOVER.search(run.text):
            errors.append(f"Slide {n}: leftover placeholder text '{run.text[:40]}'")
        if run.font.name and run.font.name not in FONTS and not run.font.name.startswith("+"):
            errors.append(f"Slide {n}: off-brand font '{run.font.name}'")
        if run.font.size and run.font.size.pt < MIN_PT and not is_footer(shape):
            errors.append(f"Slide {n}: {run.font.size.pt:g} pt text is too small: '{run.text[:40]}'")
        color = run.font.color
        gold = color is not None and color.type is not None and (
            (color.type == 2 and color.theme_color in (TC.ACCENT_2, TC.ACCENT_3))
            or (color.type == 1 and str(color.rgb) in GOLDS))
        in_card = "Card" in " ".join(s.name for s in slide.shapes)
        if gold and is_white(slide) and not in_card:
            errors.append(f"Slide {n}: gold text on white is unreadable: '{run.text[:40]}'")


def main(path):
    prs = Presentation(path)
    errors, warnings = [], []
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
    if len(names) != len(set(names)):
        errors.append("Deck: duplicate parts inside the file; PowerPoint may refuse it")
    theme = [r.target_part.blob for m in prs.slide_masters for r in m.part.rels.values()
             if r.reltype.endswith("/theme")]
    if not any(b'name="Montana State University"' in t for t in theme):
        errors.append("Deck: not built on the MSU template")
    for n, slide in enumerate(prs.slides, 1):
        check_slide(n, slide, errors, warnings)
    for label, found in (("FIX", errors), ("LOOK", warnings)):
        for line in dict.fromkeys(found):
            print(f"{label}  {line}")
    print(f"{len(prs.slides)} slides: {len(set(errors))} to fix, {len(set(warnings))} to look at")
    return 1 if errors else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
