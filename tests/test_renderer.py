"""End-to-end renderer smoke tests."""
import os
import tempfile
import pytest
from pathlib import Path

from slidelang.parser import parse
from slidelang.renderer import render


SIMPLE_DOC = """
$primary: #3498db

@slide bg=#1a1a2e

@title color=$primary font-size=44
  Slide One

@subtitle color=#ffffff
  A subtitle

@notes
  Some notes here.

---

@slide bg=#ffffff

@body font-size=18
  Body text line one
  Body text line two

@shape type=rect x=1 y=4 w=3 h=1.5 fill=#e74c3c

---

@slide bg=#0d0d1a

@title color=#3498db
  Fin
"""


def test_render_produces_file():
    doc = parse(SIMPLE_DOC)
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "test_out.pptx"
        render(doc, out, source_path=tmp + "/fake.stex")
        assert out.exists()
        assert out.stat().st_size > 0


def test_render_slide_count():
    """The .pptx must contain exactly 3 slides."""
    from pptx import Presentation
    doc = parse(SIMPLE_DOC)
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "test_out.pptx"
        render(doc, out, source_path=tmp + "/fake.stex")
        prs = Presentation(str(out))
        assert len(prs.slides) == 3


def test_render_demo_file():
    """Smoke test: render the actual demo.stex file."""
    demo = Path(__file__).parent.parent / "examples" / "demo.stex"
    if not demo.exists():
        pytest.skip("demo.stex not found")
    from slidelang.parser import parse_file
    doc = parse_file(demo)
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "demo_out.pptx"
        render(doc, out, source_path=str(demo))
        assert out.exists()
        from pptx import Presentation
        prs = Presentation(str(out))
        assert len(prs.slides) == 3
