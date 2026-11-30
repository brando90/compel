"""Stanford PhD-defense slide layout primitives and palette constants."""

from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

# --------------------------------------------------------------------------- palette
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CRIMSON = RGBColor(0x8C, 0x15, 0x15)
CRIMSON_DARK = RGBColor(0x6D, 0x10, 0x10)
CRIMSON_TINT = RGBColor(0xFD, 0xF2, 0xF2)
CHARCOAL = RGBColor(0x1F, 0x29, 0x37)
SLATE = RGBColor(0x4B, 0x55, 0x63)
MUTED = RGBColor(0x6B, 0x72, 0x80)
CARD_BG = RGBColor(0xF8, 0xF9, 0xFA)
CARD_BORDER = RGBColor(0xD1, 0xD5, 0xDB)
RULE_GRAY = RGBColor(0xE5, 0xE7, 0xEB)
GREEN_TEXT = RGBColor(0x16, 0x65, 0x34)
GREEN_BG = RGBColor(0xEC, 0xFD, 0xF5)
AMBER_TEXT = RGBColor(0x92, 0x40, 0x0E)
AMBER_BG = RGBColor(0xFF, 0xFB, 0xEB)
TABLE_HEADER_BG = RGBColor(0x8C, 0x15, 0x15)
TABLE_ALT_BG = RGBColor(0xF8, 0xF9, 0xFA)

FONT_BODY = "Arial"
TOTAL_SLIDES = 17


def new_presentation() -> Presentation:
    """Create a 16:9 widescreen presentation matching Stanford defense dimensions."""
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def blank_slide(prs: Presentation):
    """Add a clean white-background slide using the blank layout."""
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = WHITE
    return slide


def set_notes(slide, text: str) -> None:
    """Populate slide speaker notes."""
    slide.notes_slide.notes_text_frame.text = text.strip()


def add_textbox(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    text: str = "",
    *,
    font_size: float = 13.0,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = CHARCOAL,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
):
    """Add a wrapped, styled textbox with tight padding."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.03)
    tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = FONT_BODY
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    return box


def add_bullets_box(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    items: list[tuple[str, str]],
    *,
    font_size: float = 12.0,
    lead_color: RGBColor = CHARCOAL,
    body_color: RGBColor = SLATE,
    space_after: float = 5.0,
):
    """Add bold-lead / regular-body bullet paragraphs inside a single textbox."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.02)
    tf.margin_right = Inches(0.02)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, (lead, body) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if lead:
            r1 = p.add_run()
            r1.text = lead + (" " if body else "")
            r1.font.name = FONT_BODY
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = lead_color
        if body:
            r2 = p.add_run()
            r2.text = body
            r2.font.name = FONT_BODY
            r2.font.size = Pt(font_size)
            r2.font.bold = False
            r2.font.color.rgb = body_color
    return box


def add_header(
    slide,
    slide_num: int,
    tag: str,
    headline: str,
    subtitle: str,
    *,
    two_line_headline: bool = False,
) -> float:
    """Add corner tag, slide counter, claim headline, subtitle, and divider rule."""
    add_textbox(slide, 0.55, 0.16, 9.5, 0.28, tag.upper(), font_size=11.0, bold=True, color=CRIMSON)
    add_textbox(
        slide,
        11.3,
        0.16,
        1.48,
        0.28,
        f"{slide_num} / {TOTAL_SLIDES}",
        font_size=11.0,
        color=MUTED,
        align=PP_ALIGN.RIGHT,
    )
    hl_h = 0.78 if two_line_headline else 0.44
    add_textbox(slide, 0.55, 0.44, 12.23, hl_h, headline, font_size=22.0, bold=True, color=CHARCOAL)
    sub_y = 1.22 if two_line_headline else 0.90
    add_textbox(slide, 0.55, sub_y, 12.23, 0.30, subtitle, font_size=13.0, color=SLATE)
    rule_y = sub_y + 0.33
    rule = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(rule_y), Inches(12.23), Inches(0.02)
    )
    rule.fill.solid()
    rule.fill.fore_color.rgb = RULE_GRAY
    rule.line.fill.background()
    return rule_y + 0.11


def add_takeaway(
    slide,
    text: str,
    *,
    y: float = 6.30,
    h: float = 0.58,
    font_size: float = 13.8,
) -> None:
    """Add bottom Stanford crimson-tinted takeaway callout bar."""
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(y), Inches(12.23), Inches(h))
    bg.fill.solid()
    bg.fill.fore_color.rgb = CRIMSON_TINT
    bg.line.fill.background()
    bg.shadow.inherit = False

    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(y), Inches(0.09), Inches(h))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = CRIMSON
    stripe.line.fill.background()
    stripe.shadow.inherit = False

    add_textbox(
        slide,
        0.74,
        y + 0.03,
        11.95,
        h - 0.06,
        text,
        font_size=font_size,
        bold=True,
        color=CRIMSON,
        valign=MSO_ANCHOR.MIDDLE,
    )


def add_footer(slide, text: str) -> None:
    """Add concise source cue in muted 9.5pt type."""
    add_textbox(slide, 0.55, 6.95, 12.23, 0.48, text, font_size=9.0, color=MUTED)


def add_card(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    bullets: list[tuple[str, str]],
    *,
    accent: RGBColor = CRIMSON,
    bg_color: RGBColor = CARD_BG,
    title_size: float = 14.0,
    body_size: float = 11.8,
    space_after: float = 5.0,
    top_bar: bool = True,
):
    """Add rounded container card with optional top accent bar and bullets."""
    rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    rect.adjustments[0] = 0.03
    rect.fill.solid()
    rect.fill.fore_color.rgb = bg_color
    rect.line.color.rgb = CARD_BORDER
    rect.line.width = Pt(0.85)
    rect.shadow.inherit = False

    if top_bar:
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.06))
        bar.fill.solid()
        bar.fill.fore_color.rgb = accent
        bar.line.fill.background()
        bar.shadow.inherit = False

    add_textbox(
        slide,
        x + 0.16,
        y + 0.12,
        w - 0.32,
        0.34,
        title,
        font_size=title_size,
        bold=True,
        color=accent if accent != MUTED else CHARCOAL,
    )
    add_bullets_box(
        slide,
        x + 0.16,
        y + 0.48,
        w - 0.32,
        h - 0.56,
        bullets,
        font_size=body_size,
        space_after=space_after,
    )
    return rect


def add_metric_card(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    value: str,
    label: str,
    sublabel: str = "",
    *,
    accent: RGBColor = CRIMSON,
    bg_color: RGBColor = CARD_BG,
    value_size: float = 24.0,
):
    """Add rounded KPI metric card with bold numeric headline."""
    rect = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    rect.adjustments[0] = 0.04
    rect.fill.solid()
    rect.fill.fore_color.rgb = bg_color
    rect.line.color.rgb = CARD_BORDER
    rect.line.width = Pt(0.85)
    rect.shadow.inherit = False

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(0.06))
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()
    bar.shadow.inherit = False

    add_textbox(slide, x + 0.16, y + 0.14, w - 0.32, 0.48, value, font_size=value_size, bold=True, color=accent)
    add_textbox(slide, x + 0.16, y + 0.62, w - 0.32, 0.32, label, font_size=12.5, bold=True, color=CHARCOAL)
    if sublabel:
        add_textbox(slide, x + 0.16, y + 0.94, w - 0.32, h - 1.02, sublabel, font_size=10.8, color=SLATE)


def add_picture_fit(
    slide, img_path: Path, x: float, y: float, max_w: float, max_h: float, *, center: bool = True
) -> None:
    """Insert an image scaled uniformly to fit within (max_w, max_h) without distortion."""
    with Image.open(img_path) as im:
        px_w, px_h = im.size
    scale = min(max_w / px_w, max_h / px_h)
    w = px_w * scale
    h = px_h * scale
    dx = x + (max_w - w) / 2.0 if center else x
    dy = y + (max_h - h) / 2.0 if center else y
    slide.shapes.add_picture(str(img_path), Inches(dx), Inches(dy), width=Inches(w), height=Inches(h))


def _style_table_cell(
    cell,
    text: str,
    *,
    bg: RGBColor,
    fg: RGBColor,
    bold: bool,
    sz: float,
    align: PP_ALIGN,
) -> None:
    """Format a single table cell consistently."""
    cell.fill.solid()
    cell.fill.fore_color.rgb = bg
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.07)
    cell.margin_right = Inches(0.07)
    cell.margin_top = Inches(0.03)
    cell.margin_bottom = Inches(0.03)
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.name = FONT_BODY
    run.font.size = Pt(sz)
    run.font.bold = bold
    run.font.color.rgb = fg


def _table_row_colors(row_index: int, highlighted: bool):
    """Choose header, highlighted, or alternating row colors."""
    if row_index == 0:
        return TABLE_HEADER_BG, WHITE
    if highlighted:
        return CRIMSON_TINT, CRIMSON_DARK
    return [TABLE_ALT_BG, WHITE][row_index % 2], CHARCOAL


def add_table(
    slide,
    x: float,
    y: float,
    w: float,
    h: float,
    headers: list[str],
    rows: list[list[str]],
    *,
    col_widths: list[float] | None = None,
    font_size: float = 10.5,
    header_size: float = 10.8,
    highlight_rows: set[int] | None = None,
    left_cols: int = 1,
):
    """Add a styled crimson-header data table."""
    highlight_rows = highlight_rows or set()
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(x), Inches(y), Inches(w), Inches(h))
    table = shape.table
    if col_widths:
        for i, cw in enumerate(col_widths):
            table.columns[i].width = Inches(cw)

    for r_idx, row in enumerate([headers, *rows]):
        is_header = r_idx == 0
        is_hi = r_idx - 1 in highlight_rows
        bg, fg = _table_row_colors(r_idx, is_hi)
        for c_idx, val in enumerate(row):
            _style_table_cell(
                table.cell(r_idx, c_idx),
                val,
                bg=bg,
                fg=fg,
                bold=is_header or is_hi,
                sz=header_size if is_header else font_size,
                align=PP_ALIGN.LEFT if c_idx < left_cols else PP_ALIGN.CENTER,
            )
