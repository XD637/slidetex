"""Tests for SlideLang parser."""
import pytest
from slidelang.parser import parse
from slidelang.ast_nodes import Document, SlideDecl, TextBlock, ImageBlock, ShapeBlock, NotesBlock


SIMPLE = """
$primary: #3498db
$bg: #1a1a2e

@slide theme=dark bg=$bg

@title color=$primary font-size=48
  Hello World

@subtitle color=#ffffff
  Subtitle here

@notes
  These are speaker notes.

---

@slide bg=#ffffff

@body font-size=18
  - Point one
  - Point two

@image src=logo.png x=8 y=1 w=4 h=3

@shape type=oval x=1 y=5 w=2 h=2 fill=#e74c3c border=#ffffff

---

@slide bg=$bg

@title color=#ffffff
  Thank You
"""


def test_variable_count():
    doc = parse(SIMPLE)
    assert "primary" in doc.variables
    assert "bg" in doc.variables
    assert doc.variables["primary"] == "#3498db"


def test_variable_substitution():
    doc = parse(SIMPLE)
    slide = doc.slides[0]
    assert slide.bg == "#1a1a2e"


def test_slide_count():
    doc = parse(SIMPLE)
    assert len(doc.slides) == 3


def test_first_slide_children():
    doc = parse(SIMPLE)
    slide = doc.slides[0]
    kinds = [type(c).__name__ for c in slide.children]
    assert "TextBlock" in kinds
    assert "NotesBlock" in kinds


def test_title_block():
    doc = parse(SIMPLE)
    title = next(c for c in doc.slides[0].children if isinstance(c, TextBlock) and c.kind == "title")
    assert "Hello World" in title.text
    assert title.style.font_size == 48
    # Variable substitution in colour
    assert title.style.color == "#3498db"


def test_subtitle_block():
    doc = parse(SIMPLE)
    sub = next(c for c in doc.slides[0].children if isinstance(c, TextBlock) and c.kind == "subtitle")
    assert "Subtitle" in sub.text


def test_notes_block():
    doc = parse(SIMPLE)
    notes = next(c for c in doc.slides[0].children if isinstance(c, NotesBlock))
    assert "speaker notes" in notes.text


def test_second_slide_image():
    doc = parse(SIMPLE)
    img = next(c for c in doc.slides[1].children if isinstance(c, ImageBlock))
    assert img.src == "logo.png"
    assert img.x == 8.0
    assert img.w == 4.0


def test_second_slide_shape():
    doc = parse(SIMPLE)
    shape = next(c for c in doc.slides[1].children if isinstance(c, ShapeBlock))
    assert shape.shape_type == "oval"
    assert shape.fill == "#e74c3c"


def test_body_block():
    doc = parse(SIMPLE)
    body = next(c for c in doc.slides[1].children if isinstance(c, TextBlock) and c.kind == "body")
    assert "Point one" in body.text


def test_third_slide_bg_variable():
    doc = parse(SIMPLE)
    assert doc.slides[2].bg == "#1a1a2e"
