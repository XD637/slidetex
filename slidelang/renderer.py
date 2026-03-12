"""
SlideLang Renderer  (production-grade, theme-aware)
----------------------------------------------------
Walks the Document AST and calls python-pptx to produce a .pptx file.

Key improvements over v0.1:
  • Full theme integration: colours, fonts, positions from themes.py
  • Gradient fills on decorative shapes via DrawingML XML
  • Auto layout detection: hero (title+subtitle) vs content (title+body)
  • Line spacing & paragraph spacing for professional typography
  • Theme decorations applied BELOW content (shapes inserted at z=2)
"""
from __future__ import annotations
import os
import re
from pathlib import Path
from typing import Optional

from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import qn

from .ast_nodes import (
    Document, SlideDecl, TextBlock, ImageBlock,
    ShapeBlock, NotesBlock, StyleDict,
)
from .themes import get_theme

# ── Constants ────────────────────────────────────────────────────────────────

_SLIDE_W = 13.333   # inches (16:9 widescreen)
_SLIDE_H = 7.5

_ALIGN_MAP = {
    "left":    PP_ALIGN.LEFT,
    "center":  PP_ALIGN.CENTER,
    "right":   PP_ALIGN.RIGHT,
    "justify": PP_ALIGN.JUSTIFY,
}

# ── Colour utils ─────────────────────────────────────────────────────────────

def _rgb(hex_color: Optional[str]) -> Optional[RGBColor]:
    if not hex_color:
        return None
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return None
    try:
        return RGBColor(int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
    except ValueError:
        return None


def _hex_to_rgb_tuple(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


# ── Gradient fill via DrawingML XML ─────────────────────────────────────────

def _set_gradient_fill(shape, c1: str, c2: str, angle: float = 0.0) -> None:
    """
    Apply a 2-stop linear gradient fill to *shape* using raw DrawingML XML.
    angle: 0 = left→right, 90 = top→bottom, 270 = bottom→top, etc.
    """
    h1 = c1.lstrip("#").upper()
    h2 = c2.lstrip("#").upper()
    ang_emu = int(angle * 60_000)   # DrawingML stores angle in 1/60000 degree units

    ns = "xmlns:a=\"http://schemas.openxmlformats.org/drawingml/2006/main\""
    xml = (
        f'<a:gradFill {ns}>'
        f'  <a:gsLst>'
        f'    <a:gs pos="0"><a:srgbClr val="{h1}"/></a:gs>'
        f'    <a:gs pos="100000"><a:srgbClr val="{h2}"/></a:gs>'
        f'  </a:gsLst>'
        f'  <a:lin ang="{ang_emu}" scaled="0"/>'
        f'</a:gradFill>'
    )
    grad_el = parse_xml(xml)

    sp = shape._element
    spPr = sp.find(qn("p:spPr"))

    # Remove any existing fill elements
    for tag in ("a:solidFill", "a:gradFill", "a:noFill", "a:pattFill", "a:blipFill"):
        el = spPr.find(qn(tag))
        if el is not None:
            spPr.remove(el)

    # CRITICAL: fill must appear AFTER <a:prstGeom>/<a:custGeom> in spPr.
    # Inserting at hardcoded index 1 places it BEFORE prstGeom → invalid OOXML
    # → PowerPoint reports the file as corrupt.
    geom = spPr.find(qn("a:prstGeom"))
    if geom is None:
        geom = spPr.find(qn("a:custGeom"))
    if geom is not None:
        idx = list(spPr).index(geom)
        spPr.insert(idx + 1, grad_el)   # directly after geometry element
    else:
        spPr.append(grad_el)


def _set_solid_fill(shape, hex_color: str) -> None:
    rgb = _rgb(hex_color)
    if rgb:
        shape.fill.solid()
        shape.fill.fore_color.rgb = rgb


def _apply_shadow(shape) -> None:
    """Apply a subtle modern drop shadow via raw DrawingML."""
    sp = shape._element
    spPr = sp.find(qn("p:spPr"))
    if spPr is None:
        return

    # Create effect list with outer shadow
    # color: black 30% opacity (alpha=30000), blur=10pt, dist=4pt, dir=90deg
    ns = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
    xml = (
        f'<a:effectLst {ns}>'
        f'<a:outerShdw blurRad="127000" dist="50800" dir="5400000" algn="b" rotWithShape="0">'
        f'<a:srgbClr val="000000"><a:alpha val="20000"/></a:srgbClr>'
        f'</a:outerShdw>'
        f'</a:effectLst>'
    )
    effect_el = parse_xml(xml)
    
    # Needs to append after fill/geom elements
    # Remove existing effectLst if any
    existing = spPr.find(qn("a:effectLst"))
    if existing is not None:
        spPr.remove(existing)
    
    spPr.append(effect_el)


# ── Theme decoration ─────────────────────────────────────────────────────────

_SHAPE_MSO = {
    "rect":    1,   # MSO_SHAPE.RECTANGLE
    "oval":    9,   # MSO_SHAPE.OVAL
    "circle":  9,
    "rounded": 5,   # MSO_SHAPE.ROUNDED_RECTANGLE
}


def _apply_theme_decor(slide, theme: dict) -> None:
    """Render gradient accent shapes defined in the theme, pushed to back."""
    for spec in theme.get("decor", []):
        mso = _SHAPE_MSO.get(spec.get("type", "rect"), 1)
        shape = slide.shapes.add_shape(
            mso,
            Inches(spec["x"]), Inches(spec["y"]),
            Inches(spec["w"]), Inches(spec["h"]),
        )

        # Set fill FIRST (gradient or solid) — prstGeom must exist before fill
        fill2 = spec.get("fill2")
        if fill2:
            _set_gradient_fill(shape, spec["fill"], fill2, spec.get("angle", 0.0))
        else:
            _set_solid_fill(shape, spec["fill"])

        # Set border AFTER fill
        if spec.get("border"):
            rgb = _rgb(spec["border"])
            if rgb:
                shape.line.color.rgb = rgb
                shape.line.width = Pt(1)
        else:
            shape.line.fill.background()

        # Push behind content: move element to position 2 in the spTree
        sp_tree = slide.shapes._spTree
        sp_tree.remove(shape._element)
        sp_tree.insert(2, shape._element)


# ── Style resolver ───────────────────────────────────────────────────────────

def _resolve(style: StyleDict, kind: str, theme: dict) -> dict:
    """
    Merge (lowest→highest priority):
      global defaults → theme spec → explicit user style attrs
    """
    k = kind  # "title" | "subtitle" | "body"

    # Theme-specified defaults (with global fallbacks)
    tcolor   = theme.get(f"{k}_color",  "#cccccc")
    tsize    = theme.get(f"{k}_size",   18)
    tfont    = theme.get(f"{k}_font",   "Calibri")
    tbold    = theme.get(f"{k}_bold",   k == "title")
    talign   = theme.get(f"{k}_align",  "left")
    tx       = theme.get(f"{k}_x",      0.5)
    ty       = theme.get(f"{k}_y",      1.0)
    tw       = theme.get(f"{k}_w",      12.33)
    th       = theme.get(f"{k}_h",      1.5)

    return {
        "x":         style.x         if style.x         is not None else tx,
        "y":         style.y         if style.y         is not None else ty,
        "w":         style.w         if style.w         is not None else tw,
        "h":         style.h         if style.h         is not None else th,
        "bg":        style.bg,
        "radius":    style.radius,
        "shadow":    style.shadow,
        "font_size": style.font_size if style.font_size is not None else tsize,
        "font":      tfont,
        "align":     style.align     if style.align      is not None else talign,
        "color":     style.color     if style.color      is not None else tcolor,
        "bold":      style.bold      or tbold,
        "italic":    style.italic,
        "underline": style.underline,
    }


# ── Text block renderer ──────────────────────────────────────────────────────

def _render_text_block(slide, block: TextBlock, theme: dict) -> None:
    r = _resolve(block.style, block.kind, theme)

    if r["bg"] or r["radius"] or r["shadow"]:
        # Render as a rich shape (card)
        mso = 5 if r["radius"] else 1  # 5 = ROUNDED_RECTANGLE, 1 = RECTANGLE
        txBox = slide.shapes.add_shape(
            mso,
            Inches(r["x"]), Inches(r["y"]),
            Inches(r["w"]), Inches(r["h"]),
        )
        txBox.line.fill.background()  # no border by default
        
        if r["bg"]:
            _set_solid_fill(txBox, r["bg"])
        else:
            txBox.fill.background()
            
        if r["shadow"]:
            _apply_shadow(txBox)
    else:
        # Standard transparent textbox
        txBox = slide.shapes.add_textbox(
            Inches(r["x"]), Inches(r["y"]),
            Inches(r["w"]), Inches(r["h"]),
        )
        
    tf = txBox.text_frame
    tf.word_wrap = True
    
    # If it's a card, add internal padding (margins)
    if r["bg"]:
        tf.margin_left = Inches(0.4)
        tf.margin_top = Inches(0.4)
        tf.margin_right = Inches(0.4)
        tf.margin_bottom = Inches(0.4)

    color = _rgb(r["color"])
    font_size_pt = r["font_size"]
    alignment = _ALIGN_MAP.get(r["align"] or "left", PP_ALIGN.LEFT)

    lines = block.text.splitlines() or [""]
    for i, line in enumerate(lines):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = alignment

        # Line spacing — 1.25× for readability
        para.line_spacing = Pt(font_size_pt * 1.25)

        # Space between paragraphs
        if i > 0:
            from pptx.oxml.ns import qn as _qn
            pPr = para._pPr
            spcBef = parse_xml(
                f'<a:spcBef xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
                f'<a:spcPts val="{int(font_size_pt * 20)}"/></a:spcBef>'
            )
            # Only add if not already present
            existing = pPr.find(_qn("a:spcBef"))
            if existing is None:
                pPr.append(spcBef)

        # Strip leading bullet dash if present
        text = line.lstrip()
        if text.startswith("- "):
            text = text[2:]

        run = para.add_run()
        run.text = text
        run.font.name = r["font"]
        run.font.size = Pt(font_size_pt)
        run.font.bold = r["bold"]
        run.font.italic = r["italic"]
        run.font.underline = r["underline"]
        if color:
            run.font.color.rgb = color


# ── Image block renderer ─────────────────────────────────────────────────────

def _render_image_block(slide, block: ImageBlock, source_dir: str) -> None:
    img_path = block.src
    if not os.path.isabs(img_path):
        img_path = os.path.join(source_dir, img_path)
    if not os.path.isfile(img_path):
        txBox = slide.shapes.add_textbox(
            Inches(block.x), Inches(block.y),
            Inches(block.w), Inches(block.h),
        )
        tf = txBox.text_frame
        p = tf.paragraphs[0]
        run = p.add_run()
        run.text = f"[Image: {block.src}]"
        run.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
        run.font.size = Pt(12)
        run.font.italic = True
        return
    slide.shapes.add_picture(
        img_path,
        Inches(block.x), Inches(block.y),
        Inches(block.w), Inches(block.h),
    )


# ── Shape block renderer ─────────────────────────────────────────────────────

def _render_shape_block(slide, block: ShapeBlock, theme: dict) -> None:
    mso = _SHAPE_MSO.get(block.shape_type.lower(), 1)
    shape = slide.shapes.add_shape(
        mso,
        Inches(block.x), Inches(block.y),
        Inches(block.w), Inches(block.h),
    )

    # Fill
    if block.fill:
        _set_solid_fill(shape, block.fill)
    else:
        shape.fill.background()

    # Border
    if block.border:
        rgb = _rgb(block.border)
        if rgb:
            shape.line.color.rgb = rgb
            shape.line.width = Pt(1.5)
    else:
        shape.line.fill.background()
        
    if block.shadow:
        _apply_shadow(shape)


# ── Notes block renderer ─────────────────────────────────────────────────────

def _render_notes_block(slide, block: NotesBlock) -> None:
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = block.text


# ── Background ───────────────────────────────────────────────────────────────

def _set_slide_background(slide, bg: Optional[str], source_dir: str) -> None:
    if not bg:
        return
    if re.match(r'^#[0-9a-fA-F]{3,6}$', bg):
        fill = slide.background.fill
        fill.solid()
        fill.fore_color.rgb = _rgb(bg)
        return
    # Try as image path
    img_path = os.path.join(source_dir, bg)
    if os.path.isfile(img_path):
        pic = slide.shapes.add_picture(
            img_path,
            Inches(0), Inches(0),
            Inches(_SLIDE_W), Inches(_SLIDE_H),
        )
        slide.shapes._spTree.remove(pic._element)
        slide.shapes._spTree.insert(2, pic._element)


# ── Slide renderer ───────────────────────────────────────────────────────────

def _render_slide(prs: Presentation, slide_decl: SlideDecl, source_dir: str) -> None:
    theme = get_theme(slide_decl.theme)

    blank_layout = prs.slide_layouts[6]   # "Blank"
    slide = prs.slides.add_slide(blank_layout)

    # Background: slide attr > theme default
    bg = slide_decl.bg or theme.get("bg", "#1a1a2e")
    _set_slide_background(slide, bg, source_dir)

    # Theme decorations (behind all content)
    _apply_theme_decor(slide, theme)

    # Content blocks
    for child in slide_decl.children:
        if isinstance(child, TextBlock):
            _render_text_block(slide, child, theme)
        elif isinstance(child, ImageBlock):
            _render_image_block(slide, child, source_dir)
        elif isinstance(child, ShapeBlock):
            _render_shape_block(slide, child, theme)
        elif isinstance(child, NotesBlock):
            _render_notes_block(slide, child)


# ── Public API ───────────────────────────────────────────────────────────────

def render(doc: Document, output_path: str | os.PathLike,
           source_path: str | os.PathLike = ".") -> None:
    """
    Walk *doc* and write a .pptx to *output_path*.

    :param doc:         Parsed Document AST.
    :param output_path: Destination .pptx path.
    :param source_path: Source .stex/.slide file (resolves relative image paths).
    """
    source_dir = str(Path(source_path).parent.resolve())

    prs = Presentation()
    prs.slide_width  = Inches(_SLIDE_W)
    prs.slide_height = Inches(_SLIDE_H)

    for slide_decl in doc.slides:
        _render_slide(prs, slide_decl, source_dir)

    prs.save(str(output_path))
    print(f"✅  Saved {output_path}  ({len(doc.slides)} slide(s))")
