"""Build an MSU-branded .pptx from a JSON spec, on the official MSU template.

Usage: python build_deck.py spec.json out.pptx
The spec format is documented in ../references/spec.md.
"""
import copy
import json
import shutil
import sys
from datetime import date
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.enum.dml import MSO_THEME_COLOR as TC
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

TEMPLATE = Path(__file__).resolve().parents[1] / "assets/BlankMSUPowerPoint_2026.04.15.pptx"
BLUE, WHITE = 0, 2            # slide masters: standard blue with logo, white with logo
PHOTO_COVER = 2               # index of the template's ready-made photo cover slide
LEFT, WIDTH, BOTTOM = 0.92, 11.5, 6.6
NAVY, GOLD, LIGHT_GOLD, GRAY, MID_BLUE = (
    TC.ACCENT_1, TC.ACCENT_2, TC.ACCENT_3, TC.ACCENT_4, TC.ACCENT_5)
SERIES_COLORS = [NAVY, GOLD, MID_BLUE, GRAY]


class SpecError(ValueError):
    """The spec asks for something that will not fit or is incomplete."""


def need(spec, *keys):
    for key in keys:
        if not spec.get(key):
            raise SpecError(f"'{spec.get('type')}' slide needs '{key}': {spec.get('title', '')}")


def limit(items, most, what):
    if len(items) > most:
        raise SpecError(f"{len(items)} {what}; the most that fits is {most}. Split the slide.")


# ---------- template plumbing ----------

def layout(prs, master, name):
    return next(l for l in prs.slide_masters[master].slide_layouts if l.name == name)


def drop_slides(prs, keep):
    ids = prs.slides._sldIdLst
    for i, sld in enumerate(list(ids)):
        if i not in keep:
            prs.part.drop_rel(sld.rId)
            ids.remove(sld)
    # Renumber what is left, or new slides reuse its file name and corrupt the deck.
    prs.part.rename_slide_parts([sld.rId for sld in ids])


def describe(shape, text):
    shape._element.xpath(".//p:cNvPr")[0].set("descr", text)


def remove(shape):
    shape._element.getparent().remove(shape._element)


def new_slide(prs, master, name, spec, footer):
    """Add a slide, fill title and subheading, and wire up logo, footer and number."""
    if name == "Title Only" and master == WHITE and spec.get("subtitle"):
        name = "1_Title with Subtitle"
    lay = layout(prs, master, name)
    for shape in list(lay.shapes):       # some template layouts stamp an old fixed date
        if not shape.is_placeholder and shape.name in ("Date", "Slide Number"):
            remove(shape)
    slide = prs.slides.add_slide(lay)
    roles = {p.placeholder_format.idx: p.name for p in lay.placeholders}
    slide.shapes.title.text_frame.text = spec["title"]
    for ph in list(slide.placeholders):
        role = roles[ph.placeholder_format.idx]
        if "Logo" in role:
            ph.name = "MSU Logo"
            describe(ph, "Montana State University logo")
        elif role.startswith("Sub"):
            if spec.get("subtitle"):
                ph.text_frame.text = spec["subtitle"]
                place(ph, (LEFT, 1.3, WIDTH, 0.6))
                paint(ph.text_frame.paragraphs[0].runs[0], 22)
            else:
                remove(ph)
    if name != "Section Header":
        fit_title(slide, spec, *((32, 130, 1.7) if master == BLUE else (32, 46, 0.9)))
    for ph in layout(prs, master, "Section Header").placeholders:
        kind = ph._element.xpath(".//p:ph/@type")
        if kind and kind[0] in ("ftr", "sldNum"):
            add_footer_part(slide, ph, kind[0], footer, on_blue=master == BLUE)
    if spec.get("notes"):
        slide.notes_slide.notes_text_frame.text = spec["notes"]
    return slide


def place(shape, box):
    shape.left, shape.top, shape.width, shape.height = [Inches(v) for v in box]


def fit_title(slide, spec, size, most, height):
    """Same title spot and size on every slide, and no title long enough to spill."""
    if len(spec["title"]) > most:
        raise SpecError(f"Title is {len(spec['title'])} characters; the most is {most}: "
                        f"{spec['title']}")
    title = slide.shapes.title
    place(title, (LEFT, 0.4, WIDTH, height))
    title.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    paint(title.text_frame.paragraphs[0].runs[0], size)


def add_footer_part(slide, layout_ph, kind, footer, on_blue):
    el = copy.deepcopy(layout_ph._element)
    slide.shapes._spTree.append(el)
    el.xpath(".//p:cNvPr")[0].set("id", str(100 + len(slide.shapes)))
    shape = slide.shapes[-1]
    if kind == "ftr":
        shape.text_frame.text = footer
        place(shape, (4.42, 6.95, 4.5, 0.4))
        shape.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
        shape.text_frame.paragraphs[0].runs[0].font.size = Pt(12)
    else:                      # the template's number sits under its logo, so move it left
        place(shape, (LEFT, 6.95, 1.5, 0.4))
        shape.text_frame.paragraphs[0].alignment = PP_ALIGN.LEFT
    for props in shape._element.xpath(".//a:r/a:rPr | .//a:fld/a:rPr"):
        for old in props.findall(qn("a:solidFill")):
            props.remove(old)
        fill = props.makeelement(qn("a:solidFill"), {})
        fill.append(fill.makeelement(qn("a:schemeClr"), {"val": "bg1" if on_blue else "accent4"}))
        props.insert(0, fill)


# ---------- drawing helpers ----------

def top_of(spec):
    return 2.05 if spec.get("subtitle") else 1.6


def paint(run, size=None, color=None, bold=None):
    if size:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.theme_color = color
    if bold is not None:
        run.font.bold = bold


def text_box(slide, box, text, size, color=TC.TEXT_1, bold=False, align=PP_ALIGN.LEFT,
             anchor=MSO_ANCHOR.TOP):
    shape = slide.shapes.add_textbox(*[Inches(v) for v in box])
    fill_text(shape.text_frame, text, size, color, bold, align, anchor)
    return shape


def fill_text(frame, text, size, color, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    frame.word_wrap = True
    frame.vertical_anchor = anchor
    para = frame.paragraphs[0]
    para.alignment = align
    run = para.add_run()
    run.text = text
    run.font.name = "+mn-lt"             # theme body font, whatever it is
    paint(run, size, color, bold)


def panel(slide, box, fill):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, *[Inches(v) for v in box])
    shape.adjustments[0] = 0.05
    shape.fill.solid()
    shape.fill.fore_color.theme_color = fill
    shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def fill_bullets(frame, items, size):
    """items: strings, or [text, [sub-items]]. **bold** marks key terms."""
    first = True
    for item in items:
        text, subs = (item, []) if isinstance(item, str) else (item[0], item[1])
        for level, line in [(0, text)] + [(1, s) for s in subs]:
            para = frame.paragraphs[0] if first else frame.add_paragraph()
            first = False
            para.level = level
            para.space_after = Pt(6)
            for i, part in enumerate(line.split("**")):
                if part:
                    run = para.add_run()
                    run.text = part
                    paint(run, size - 4 * level, bold=True if i % 2 else None)


def takeaway(slide, text):
    """One-line 'so what' strip above the footer."""
    shape = panel(slide, (LEFT, 5.85, WIDTH, 0.7), LIGHT_GOLD)
    fill_text(shape.text_frame, text, 20, NAVY, True, anchor=MSO_ANCHOR.MIDDLE)


# ---------- slide types ----------

def cover(prs, slide, spec):
    need(spec, "title", "subtitle")
    title = next(s for s in slide.shapes if s.name == "Title")
    sub = next(s for s in slide.shapes if s.name == "Subtitle")
    title.text_frame.paragraphs[0].runs[0].text = spec["title"]
    for run in title.text_frame.paragraphs[0].runs[1:]:
        run.text = ""
    sub.text_frame.paragraphs[0].runs[0].text = spec["subtitle"]
    if spec.get("detail"):
        para = sub.text_frame.add_paragraph()
        para.alignment = PP_ALIGN.CENTER
        run = para.add_run()
        run.text = spec["detail"]
        paint(run, 20, GOLD)
    for shape in slide.shapes:
        if shape.name == "MSU Logo":
            describe(shape, "Montana State University logo")
        elif shape.name == "Background Image":
            describe(shape, "Montana Hall on the Montana State University campus")
    slide.notes_slide.notes_text_frame.text = spec.get("notes", "")


def section(prs, spec, footer):
    slide = new_slide(prs, BLUE, "Section Header", spec, footer)
    body = next(p for p in slide.placeholders if p.placeholder_format.idx == 1)
    body.text_frame.text = spec.get("text", "")
    if not spec.get("text"):
        remove(body)


def bullets(prs, spec, footer):
    need(spec, "items")
    limit(spec["items"], 6, "bullets")
    slide = new_slide(prs, WHITE, "Title and Content", spec, footer)
    body = next(p for p in slide.placeholders if p.placeholder_format.idx == 1)
    bottom = 5.7 if spec.get("takeaway") else BOTTOM
    top = top_of(spec)
    body.left, body.top, body.width, body.height = (
        Inches(LEFT), Inches(top), Inches(WIDTH), Inches(bottom - top))
    fill_bullets(body.text_frame, spec["items"], 26)
    if spec.get("takeaway"):
        takeaway(slide, spec["takeaway"])


def two_column(prs, spec, footer):
    need(spec, "left", "right")
    slide = new_slide(prs, WHITE, "Two Content", spec, footer)
    bottom = 5.7 if spec.get("takeaway") else BOTTOM
    for idx, key, x in ((1, "left", LEFT), (2, "right", 6.75)):
        side = spec[key]
        limit(side["items"], 5, f"items in the {key} column")
        text_box(slide, (x, 1.6, 5.5, 0.55), side["heading"], 24, NAVY, True)
        body = next(p for p in slide.placeholders if p.placeholder_format.idx == idx)
        body.left, body.top, body.width, body.height = (
            Inches(x), Inches(2.2), Inches(5.5), Inches(bottom - 2.2))
        fill_bullets(body.text_frame, side["items"], 22)
    if spec.get("takeaway"):
        takeaway(slide, spec["takeaway"])


def table(prs, spec, footer):
    need(spec, "columns", "rows")
    rows, cols = spec["rows"], spec["columns"]
    limit(rows, 8, "table rows")
    limit(cols, 7, "table columns")
    if any(len(r) != len(cols) for r in rows):
        raise SpecError(f"Row length does not match the columns: {spec['title']}")
    slide = new_slide(prs, WHITE, "Title Only", spec, footer)
    top = top_of(spec) + 0.1
    room = (5.7 if spec.get("takeaway") else BOTTOM) - top
    height = min(0.75, room / (len(rows) + 1))
    frame = slide.shapes.add_table(len(rows) + 1, len(cols), Inches(LEFT), Inches(top),
                                   Inches(WIDTH), Inches(height * (len(rows) + 1)))
    frame.name = "Table"
    describe(frame, spec.get("alt") or f"Table: {spec['title']}. Columns: {', '.join(cols)}.")
    size = 20 if len(rows) <= 6 else 16
    for r, row in enumerate([cols] + rows):
        frame.table.rows[r].height = Inches(height)
        for c, value in enumerate(row):
            style_cell(frame.table.cell(r, c), str(value), size, r, c,
                       marked=(r - 1) in spec.get("highlight_rows", []))
    if spec.get("takeaway"):
        takeaway(slide, spec["takeaway"])


def style_cell(cell, value, size, r, c, marked):
    cell.fill.solid()
    if r == 0:
        cell.fill.fore_color.theme_color = NAVY
    elif marked:
        cell.fill.fore_color.theme_color = LIGHT_GOLD
    else:
        cell.fill.fore_color.rgb = RGBColor(0xFF, 0xFF, 0xFF) if r % 2 else RGBColor(0xF2, 0xF4, 0xF9)
    fill_text(cell.text_frame, value, size, TC.BACKGROUND_1 if r == 0 else TC.TEXT_1,
              r == 0 or marked, PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE


CHARTS = {"column": XL_CHART_TYPE.COLUMN_CLUSTERED, "bar": XL_CHART_TYPE.BAR_CLUSTERED,
          "histogram": XL_CHART_TYPE.COLUMN_CLUSTERED, "line": XL_CHART_TYPE.LINE_MARKERS,
          "scatter": XL_CHART_TYPE.XY_SCATTER}


def chart(prs, spec, footer):
    need(spec, "chart", "series", "x_title", "y_title", "alt")
    kind = spec["chart"]
    if kind not in CHARTS:
        raise SpecError(f"Chart must be one of {', '.join(CHARTS)}")
    limit(spec["series"], 4, "chart series")
    if kind == "scatter":
        data = XyChartData()
        for s in spec["series"]:
            series = data.add_series(s["name"])
            for x, y in s["points"]:
                series.add_data_point(x, y)
    else:
        need(spec, "categories")
        data = CategoryChartData()
        data.categories = spec["categories"]
        for s in spec["series"]:
            data.add_series(s["name"], s["values"])
    slide = new_slide(prs, WHITE, "Title Only", spec, footer)
    top = top_of(spec)
    bottom = 5.7 if spec.get("takeaway") else BOTTOM
    frame = slide.shapes.add_chart(CHARTS[kind], Inches(LEFT), Inches(top), Inches(WIDTH),
                                   Inches(bottom - top), data)
    frame.name = "Chart"
    describe(frame, spec["alt"])
    style_chart(frame.chart, kind, spec)
    if spec.get("takeaway"):
        takeaway(slide, spec["takeaway"])


def style_chart(ch, kind, spec):
    ch.has_title = False
    ch.font.size = Pt(16)
    ch.has_legend = len(spec["series"]) > 1
    if ch.has_legend:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
    for axis, label in ((ch.category_axis, spec["x_title"]), (ch.value_axis, spec["y_title"])):
        axis.has_title = True
        axis.axis_title.text_frame.text = label
        paint(axis.axis_title.text_frame.paragraphs[0].runs[0], 16, TC.TEXT_1, True)
        axis.has_major_gridlines = False
    if spec.get("y_min") is not None:
        ch.value_axis.minimum_scale = spec["y_min"]
    elif kind in ("column", "bar", "histogram"):
        ch.value_axis.minimum_scale = 0          # bars must start at zero to be honest
    if spec.get("y_max") is not None:
        ch.value_axis.maximum_scale = spec["y_max"]
    if spec.get("x_min") is not None and kind == "scatter":
        ch.category_axis.minimum_scale = spec["x_min"]
    if spec.get("number_format"):
        ch.value_axis.tick_labels.number_format = spec["number_format"]
        ch.value_axis.tick_labels.number_format_is_linked = False
    plot = ch.plots[0]
    if kind in ("column", "bar", "histogram"):
        plot.gap_width = 4 if kind == "histogram" else 70
        if kind != "histogram" or spec.get("data_labels"):
            plot.has_data_labels = True
            plot.data_labels.font.size = Pt(16)
            if spec.get("number_format"):
                plot.data_labels.number_format = spec["number_format"]
                plot.data_labels.number_format_is_linked = False
    for series, color in zip(plot.series, SERIES_COLORS):
        if kind in ("line", "scatter"):
            series.marker.size = 9
            series.marker.format.fill.solid()
            series.marker.format.fill.fore_color.theme_color = color
        if kind == "line":
            series.format.line.color.theme_color = color
            series.smooth = False
        elif kind == "scatter":
            series.format.line.fill.background()
        else:
            series.format.fill.solid()
            series.format.fill.fore_color.theme_color = color


def cards(prs, spec, footer):
    need(spec, "cards")
    items = spec["cards"]
    limit(items, 4, "cards")
    slide = new_slide(prs, WHITE, "Title Only", spec, footer)
    gap, top = 0.35, top_of(spec) + 0.15
    bottom = 5.55 if spec.get("takeaway") else 6.3
    if not any(card.get("value") for card in items):
        bottom = min(bottom, top + 3.0)
    width = (WIDTH - gap * (len(items) - 1)) / len(items)
    for i, card in enumerate(items):
        x = LEFT + i * (width + gap)
        panel(slide, (x, top, width, bottom - top), NAVY).name = f"Card {i + 1}"
        y = top + 0.25
        if card.get("value"):
            text_box(slide, (x + 0.2, y, width - 0.4, 1.0), card["value"], 48, GOLD, True)
            y += 1.05
        if len(card["heading"]) > 60 // len(items):
            raise SpecError(f"Card heading is too long: {card['heading']}")
        text_box(slide, (x + 0.2, y, width - 0.4, 0.55), card["heading"], 24,
                 TC.BACKGROUND_1, True)
        text_box(slide, (x + 0.2, y + 0.65, width - 0.4, bottom - y - 0.8), card["text"], 20,
                 TC.BACKGROUND_1)
    if spec.get("takeaway"):
        takeaway(slide, spec["takeaway"])


def question(prs, spec, footer):
    """Full-blue discussion or vote slide. The title is the question."""
    options = spec.get("options", [])
    limit(options, 4, "options")
    slide = new_slide(prs, BLUE, "Title Only", spec, footer)
    for i, option in enumerate(options):
        shape = panel(slide, (LEFT, 2.5 + i * 0.98, WIDTH, 0.8), TC.BACKGROUND_1)
        shape.name = f"Option {chr(65 + i)}"
        fill_text(shape.text_frame, f"{chr(65 + i)}.  {option}", 24, NAVY, True,
                  anchor=MSO_ANCHOR.MIDDLE)
    if spec.get("prompt"):
        text_box(slide, (LEFT, 6.25 if options else 2.6, 10.0, 0.6), spec["prompt"],
                 20 if options else 28, GOLD, True)


def image(prs, spec, footer):
    need(spec, "path", "alt")
    slide = new_slide(prs, WHITE, "Title Only", spec, footer)
    top = top_of(spec)
    room = (5.7 if spec.get("takeaway") else BOTTOM) - top
    pic = slide.shapes.add_picture(spec["path"], Inches(LEFT), Inches(top))
    scale = min(Inches(WIDTH) / pic.width, Inches(room) / pic.height)
    pic.width, pic.height = int(pic.width * scale), int(pic.height * scale)
    pic.left = Inches(LEFT) + (Inches(WIDTH) - pic.width) // 2
    describe(pic, spec["alt"])
    if spec.get("takeaway"):
        takeaway(slide, spec["takeaway"])


TYPES = {f.__name__: f for f in
         (section, bullets, two_column, table, chart, cards, question, image)}


def archive_existing(out):
    if out.exists():
        folder = out.parent / "archive"
        folder.mkdir(exist_ok=True)
        base, n = f"{out.stem}-{date.today().isoformat()}", 1
        target = folder / f"{base}.pptx"
        while target.exists():
            n += 1
            target = folder / f"{base}-v{n}.pptx"
        shutil.copy2(out, target)
        print("Archived the old version:", target)


def build(spec, out):
    slides = spec["slides"]
    if slides[0]["type"] != "cover":
        raise SpecError("The first slide must be a 'cover'.")
    prs = Presentation(str(TEMPLATE))
    drop_slides(prs, keep={PHOTO_COVER})
    cover(prs, prs.slides[0], slides[0])
    for item in slides[1:]:
        if item["type"] not in TYPES:
            raise SpecError(f"Unknown slide type '{item['type']}'. Use: {', '.join(TYPES)}")
        need(item, "title")
        TYPES[item["type"]](prs, item, spec["footer"])
    prs.core_properties.title = slides[0]["title"]
    prs.core_properties.author = spec.get("author", "")
    prs.core_properties.subject = spec["footer"]
    archive_existing(out)
    prs.save(str(out))
    print(f"Built {out} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    try:
        build(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), Path(sys.argv[2]))
    except SpecError as err:
        sys.exit(f"Spec problem: {err}")
