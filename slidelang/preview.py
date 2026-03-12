"""
SlideLang Live Preview Server
-------------------------------
Flask app that converts a parsed Document into an HTML approximation
for rapid visual feedback — no need to open PowerPoint every time.

Poll-based hot-reload: the page polls /api/slides every 2 seconds;
if the file changes, it re-parses and returns fresh slide HTML.
"""
from __future__ import annotations
import os
import time
import hashlib
from pathlib import Path

from flask import Flask, jsonify, render_template_string

from .parser import parse_file
from .ast_nodes import (
    Document, SlideDecl, TextBlock, ImageBlock, ShapeBlock, NotesBlock,
)

# ── Slide → HTML ──────────────────────────────────────────────────────────────

_SLIDE_W_PX = 960
_SLIDE_H_PX = 540   # 16:9

def _color_or_default(c: str | None, default: str) -> str:
    return c if c else default


def _slide_to_html(slide: SlideDecl, idx: int) -> str:
    parts: list[str] = []

    # background
    bg_style = ""
    if slide.bg:
        if slide.bg.startswith("#"):
            bg_style = f"background:{slide.bg};"
        else:
            bg_style = f"background:url('/static_img/{slide.bg}') center/cover no-repeat;"

    parts.append(f'<div class="slide" id="slide-{idx}" style="{bg_style}">')

    for child in slide.children:
        if isinstance(child, TextBlock):
            geo = _text_geo(child)
            color = _color_or_default(child.style.color, "#ffffff" if slide.bg and slide.bg.startswith("#") else "#111")
            fw = "bold" if child.style.bold else "normal"
            fs = (child.style.font_size or 24)
            fi = "italic" if child.style.italic else "normal"
            ta = child.style.align or ("center" if child.kind in ("title", "subtitle") else "left")
            text_html = child.text.replace("\n", "<br>")
            parts.append(
                f'<div class="block {child.kind}" style="'
                f'left:{geo["x"]}%;top:{geo["y"]}%;'
                f'width:{geo["w"]}%;min-height:{geo["h"]}%;'
                f'font-size:{fs}px;color:{color};font-weight:{fw};'
                f'font-style:{fi};text-align:{ta}'
                f'">{text_html}</div>'
            )

        elif isinstance(child, ImageBlock):
            geo = _img_geo(child)
            parts.append(
                f'<div class="block image" style="'
                f'left:{geo["x"]}%;top:{geo["y"]}%;'
                f'width:{geo["w"]}%;height:{geo["h"]}%;'
                f'background:rgba(255,255,255,0.15);border:2px dashed #aaa;'
                f'display:flex;align-items:center;justify-content:center;'
                f'font-size:12px;color:#ccc'
                f'">🖼 {os.path.basename(child.src)}</div>'
            )

        elif isinstance(child, ShapeBlock):
            geo = _shape_geo(child)
            fill = child.fill or "rgba(52,152,219,0.6)"
            border = f"2px solid {child.border}" if child.border else "none"
            radius = "50%" if child.shape_type in ("oval", "circle") else "4px"
            parts.append(
                f'<div class="block shape" style="'
                f'left:{geo["x"]}%;top:{geo["y"]}%;'
                f'width:{geo["w"]}%;height:{geo["h"]}%;'
                f'background:{fill};border:{border};border-radius:{radius}'
                f'"></div>'
            )

        elif isinstance(child, NotesBlock):
            parts.append(
                f'<div class="notes-label">📝 Notes: {child.text[:80]}</div>'
            )

    parts.append("</div>")  # close .slide
    return "\n".join(parts)


# px to % of slide dims (slide is 13.33 × 7.5 inches at 72 dpi)
_W_IN = 13.333
_H_IN = 7.5

def _pct(inches: float, total_in: float) -> float:
    return round(inches / total_in * 100, 2)

def _text_geo(b: TextBlock) -> dict:
    from .renderer import _DEFAULTS
    defs = _DEFAULTS.get(b.kind, dict(x=0.5, y=1.0, w=12.33, h=5.0))
    x = b.style.x if b.style.x is not None else defs["x"]
    y = b.style.y if b.style.y is not None else defs["y"]
    w = b.style.w if b.style.w is not None else defs["w"]
    h = b.style.h if b.style.h is not None else defs["h"]
    return {"x": _pct(x, _W_IN), "y": _pct(y, _H_IN),
            "w": _pct(w, _W_IN), "h": _pct(h, _H_IN)}

def _img_geo(b: ImageBlock) -> dict:
    return {"x": _pct(b.x, _W_IN), "y": _pct(b.y, _H_IN),
            "w": _pct(b.w, _W_IN), "h": _pct(b.h, _H_IN)}

def _shape_geo(b: ShapeBlock) -> dict:
    return {"x": _pct(b.x, _W_IN), "y": _pct(b.y, _H_IN),
            "w": _pct(b.w, _W_IN), "h": _pct(b.h, _H_IN)}


# ── Flask App ─────────────────────────────────────────────────────────────────

_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SlideLang Preview</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
<style>
*{box-sizing:border-box;margin:0;padding:0}
body{background:#0f0f14;color:#e2e2e2;font-family:'Inter',sans-serif;display:flex;height:100vh;overflow:hidden}

/* Sidebar */
#sidebar{width:220px;min-width:220px;background:#18181f;border-right:1px solid #2a2a3a;overflow-y:auto;padding:12px 8px;display:flex;flex-direction:column;gap:8px}
#sidebar h2{font-size:12px;text-transform:uppercase;letter-spacing:.12em;color:#888;padding:4px 8px 8px}
.thumb{cursor:pointer;border:2px solid transparent;border-radius:6px;overflow:hidden;aspect-ratio:16/9;position:relative;transition:border-color .2s}
.thumb:hover{border-color:#3498db}
.thumb.active{border-color:#3498db}
.thumb-inner{width:100%;height:100%;transform-origin:top left;pointer-events:none}
.slide-num{position:absolute;bottom:4px;right:6px;font-size:9px;color:rgba(255,255,255,.5);font-weight:600}

/* Main area */
#main{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;padding:20px;overflow:auto}
#slide-label{font-size:12px;color:#555;letter-spacing:.08em}
#stage{position:relative;width:960px;min-width:300px;aspect-ratio:16/9}

/* Slides */
.slide{position:absolute;inset:0;background:#1a1a2e;overflow:hidden}
.block{position:absolute;padding:6px 10px;line-height:1.4}
.title{font-weight:700}
.notes-label{position:absolute;bottom:6px;right:8px;font-size:10px;color:rgba(255,255,255,.35);font-style:italic}

/* Controls */
#controls{display:flex;gap:12px;align-items:center}
#controls button{background:#3498db;border:none;color:#fff;padding:6px 16px;border-radius:6px;cursor:pointer;font-size:13px;font-family:inherit;transition:background .2s}
#controls button:hover{background:#2176ae}
#controls span{font-size:13px;color:#888}

/* Header bar */
#topbar{position:fixed;top:0;left:0;right:0;height:40px;background:#18181f;border-bottom:1px solid #2a2a3a;display:flex;align-items:center;padding:0 16px;gap:12px;z-index:100}
#topbar .brand{font-size:14px;font-weight:700;color:#3498db;letter-spacing:.05em}
#topbar .file{font-size:12px;color:#555}
#topbar .pill{margin-left:auto;background:#1e3a5f;color:#3498db;font-size:11px;padding:2px 10px;border-radius:20px}
body{padding-top:40px}
</style>
</head>
<body>

<div id="topbar">
  <span class="brand">⧉ SlideLang</span>
  <span class="file">{{ filename }}</span>
  <span class="pill" id="status-pill">Live</span>
</div>

<div id="sidebar">
  <h2>Slides</h2>
  <div id="thumb-list"></div>
</div>

<div id="main">
  <div id="stage"></div>
  <div id="controls">
    <button onclick="changeSlide(-1)">◀</button>
    <span id="slide-counter">1 / 1</span>
    <button onclick="changeSlide(1)">▶</button>
  </div>
  <div id="slide-label">Use ← → arrow keys or click the sidebar</div>
</div>

<script>
let slides = [];
let current = 0;
let lastHash = null;

async function fetchSlides() {
  const resp = await fetch('/api/slides');
  const data = await resp.json();
  if (data.hash !== lastHash) {
    lastHash = data.hash;
    slides = data.slides;
    renderAll();
  }
  document.getElementById('status-pill').textContent =
    data.error ? '⚠ Error' : 'Live';
}

function setSlide(idx) {
  current = Math.max(0, Math.min(idx, slides.length - 1));
  document.getElementById('stage').innerHTML = slides[current] || '';
  document.getElementById('slide-counter').textContent =
    `${current + 1} / ${slides.length}`;
  document.querySelectorAll('.thumb').forEach((t, i) => {
    t.classList.toggle('active', i === current);
  });
}

function changeSlide(delta) {
  setSlide(current + delta);
}

function renderAll() {
  const list = document.getElementById('thumb-list');
  list.innerHTML = '';
  slides.forEach((html, i) => {
    const wrapper = document.createElement('div');
    wrapper.className = 'thumb' + (i === current ? ' active' : '');
    wrapper.onclick = () => setSlide(i);

    const inner = document.createElement('div');
    inner.className = 'thumb-inner';
    // Scale the 960px slide down to ~190px thumbnail
    const scale = 186 / 960;
    inner.style.transform = `scale(${scale})`;
    inner.style.width = (100 / scale) + '%';
    inner.style.height = (100 / scale) + '%';
    inner.innerHTML = html;

    const num = document.createElement('span');
    num.className = 'slide-num';
    num.textContent = i + 1;

    wrapper.appendChild(inner);
    wrapper.appendChild(num);
    list.appendChild(wrapper);
  });
  setSlide(current);
}

document.addEventListener('keydown', e => {
  if (e.key === 'ArrowRight' || e.key === 'ArrowDown') changeSlide(1);
  if (e.key === 'ArrowLeft'  || e.key === 'ArrowUp')   changeSlide(-1);
});

fetchSlides();
setInterval(fetchSlides, 2000);
</script>
</body>
</html>
"""


def create_app(source_path: str) -> Flask:
    app = Flask(__name__)
    app.config["SOURCE_PATH"] = source_path

    _cache: dict = {"hash": None, "slides": [], "error": None}

    def _reload() -> None:
        try:
            with open(source_path, encoding="utf-8") as f:
                content = f.read()
            h = hashlib.md5(content.encode()).hexdigest()
            if h == _cache["hash"]:
                return
            doc = parse_file(source_path)
            html_slides = [_slide_to_html(s, i) for i, s in enumerate(doc.slides)]
            _cache.update({"hash": h, "slides": html_slides, "error": None})
        except Exception as exc:
            _cache["error"] = str(exc)

    @app.route("/")
    def index():
        _reload()
        return render_template_string(
            _TEMPLATE,
            filename=os.path.basename(source_path),
        )

    @app.route("/api/slides")
    def api_slides():
        _reload()
        return jsonify(_cache)

    return app
