"""
SlideLang Theme Registry
-------------------------
6 production-quality prebuilt themes. Each theme specifies the full
visual system: background, typography, accent colours, and decorative elements.

Decorative element format (list of dicts):
  type:   "rect" | "oval"
  x,y,w,h: inches
  fill:   hex colour (solid or gradient start)
  fill2:  hex colour (gradient end) or None for solid
  angle:  gradient angle in degrees (0=left→right, 90=top→bottom)
  border: hex border colour or None
"""
from __future__ import annotations

THEMES: dict[str, dict] = {

    # ── Nova ────── dark tech/SaaS ──────────────────────────────────────────
    "nova": {
        "bg":              "#080818",
        "title_color":     "#60a5fa",
        "title_size":      46,
        "title_font":      "Segoe UI",
        "title_bold":      True,
        "title_x":         0.55,  "title_y":  1.0,
        "title_w":         12.2,  "title_h":  1.7,
        "title_align":     "left",
        "subtitle_color":  "#e2e8f0",
        "subtitle_size":   25,
        "subtitle_x":      0.55,  "subtitle_y": 2.75,
        "subtitle_w":      12.2,  "subtitle_h": 1.1,
        "subtitle_align":  "left",
        "body_color":      "#94a3b8",
        "body_size":       19,
        "body_x":          0.55,  "body_y":   2.0,
        "body_w":          12.2,  "body_h":   5.0,
        "body_align":      "left",
        "accent":  "#3b82f6",
        "accent2": "#8b5cf6",
        "decor": [
            # Full-width gradient top bar
            {"type": "rect", "x": 0.0, "y": 0.0,  "w": 13.333, "h": 0.07,
             "fill": "#3b82f6", "fill2": "#8b5cf6", "angle": 0, "border": None},
            # Bottom bar
            {"type": "rect", "x": 0.0, "y": 7.43, "w": 13.333, "h": 0.07,
             "fill": "#8b5cf6", "fill2": "#3b82f6", "angle": 0, "border": None},
            # Top-right circle accent
            {"type": "oval", "x": 12.1, "y": 0.15, "w": 0.65, "h": 0.65,
             "fill": "#3b82f6", "fill2": "#8b5cf6", "angle": 135, "border": None},
            # Bottom-left small circle
            {"type": "oval", "x": 0.25, "y": 6.8,  "w": 0.45, "h": 0.45,
             "fill": "#8b5cf6", "fill2": None, "angle": 0, "border": None},
        ],
    },

    # ── Clean ───── minimal white business ─────────────────────────────────
    "clean": {
        "bg":              "#ffffff",
        "title_color":     "#1e293b",
        "title_size":      38,
        "title_font":      "Segoe UI",
        "title_bold":      True,
        "title_x":         0.7,   "title_y":  0.8,
        "title_w":         11.8,  "title_h":  1.5,
        "title_align":     "left",
        "subtitle_color":  "#475569",
        "subtitle_size":   22,
        "subtitle_x":      0.7,   "subtitle_y": 2.45,
        "subtitle_w":      11.8,  "subtitle_h": 1.0,
        "subtitle_align":  "left",
        "body_color":      "#334155",
        "body_size":       18,
        "body_x":          0.7,   "body_y":   2.0,
        "body_w":          11.8,  "body_h":   5.0,
        "body_align":      "left",
        "accent":  "#2563eb",
        "accent2": "#60a5fa",
        "decor": [
            # Left sidebar accent bar (gradient)
            {"type": "rect", "x": 0.0, "y": 0.0, "w": 0.18, "h": 7.5,
             "fill": "#2563eb", "fill2": "#60a5fa", "angle": 90, "border": None},
            # Bottom strip
            {"type": "rect", "x": 0.0, "y": 7.32, "w": 13.333, "h": 0.18,
             "fill": "#f1f5f9", "fill2": None, "angle": 0, "border": None},
        ],
    },

    # ── Ember ───── warm dark fire tones ────────────────────────────────────
    "ember": {
        "bg":              "#0c0a09",
        "title_color":     "#fb923c",
        "title_size":      46,
        "title_font":      "Segoe UI",
        "title_bold":      True,
        "title_x":         0.55,  "title_y":  1.0,
        "title_w":         12.2,  "title_h":  1.7,
        "title_align":     "left",
        "subtitle_color":  "#fde68a",
        "subtitle_size":   24,
        "subtitle_x":      0.55,  "subtitle_y": 2.8,
        "subtitle_w":      12.2,  "subtitle_h": 1.0,
        "subtitle_align":  "left",
        "body_color":      "#d4b896",
        "body_size":       19,
        "body_x":          0.55,  "body_y":   2.0,
        "body_w":          12.2,  "body_h":   5.0,
        "body_align":      "left",
        "accent":  "#f97316",
        "accent2": "#dc2626",
        "decor": [
            # Top thin gradient line
            {"type": "rect", "x": 0.0, "y": 0.0, "w": 13.333, "h": 0.07,
             "fill": "#f97316", "fill2": "#dc2626", "angle": 0, "border": None},
            # Bottom warm fade
            {"type": "rect", "x": 0.0, "y": 6.85, "w": 13.333, "h": 0.65,
             "fill": "#7c2d12", "fill2": "#0c0a09", "angle": 90, "border": None},
            # Bottom-right ember circle
            {"type": "oval", "x": 11.4, "y": 5.7, "w": 1.7, "h": 1.7,
             "fill": "#7c2d12", "fill2": "#f97316", "angle": 135, "border": None},
        ],
    },

    # ── Forest ──── premium dark green + gold ────────────────────────────────
    "forest": {
        "bg":              "#0d2117",
        "title_color":     "#d4a017",
        "title_size":      44,
        "title_font":      "Segoe UI",
        "title_bold":      True,
        "title_x":         0.55,  "title_y":  1.0,
        "title_w":         12.2,  "title_h":  1.7,
        "title_align":     "left",
        "subtitle_color":  "#a7c4a0",
        "subtitle_size":   23,
        "subtitle_x":      0.55,  "subtitle_y": 2.75,
        "subtitle_w":      12.2,  "subtitle_h": 1.0,
        "subtitle_align":  "left",
        "body_color":      "#86b38a",
        "body_size":       19,
        "body_x":          0.55,  "body_y":   2.0,
        "body_w":          12.2,  "body_h":   5.0,
        "body_align":      "left",
        "accent":  "#d4a017",
        "accent2": "#16a34a",
        "decor": [
            # Gold bottom accent
            {"type": "rect", "x": 0.0, "y": 7.3, "w": 13.333, "h": 0.2,
             "fill": "#d4a017", "fill2": "#a37c0d", "angle": 0, "border": None},
            # Top green line
            {"type": "rect", "x": 0.0, "y": 0.0, "w": 13.333, "h": 0.06,
             "fill": "#16a34a", "fill2": "#d4a017", "angle": 0, "border": None},
            # Right dark strip
            {"type": "rect", "x": 12.83, "y": 0.0, "w": 0.55, "h": 7.5,
             "fill": "#071510", "fill2": None, "angle": 0, "border": None},
        ],
    },

    # ── Academic ── LaTeX-inspired clean ────────────────────────────────────
    "academic": {
        "bg":              "#fafafa",
        # title lives INSIDE the navy header band → white text
        "title_color":     "#ffffff",
        "title_size":      34,
        "title_font":      "Segoe UI",
        "title_bold":      True,
        "title_x":         0.35,  "title_y":  0.18,
        "title_w":         12.6,  "title_h":  0.88,
        "title_align":     "left",
        "subtitle_color":  "#2d5a9e",
        "subtitle_size":   21,
        "subtitle_x":      0.35,  "subtitle_y": 1.3,
        "subtitle_w":      12.6,  "subtitle_h": 0.9,
        "subtitle_align":  "left",
        "body_color":      "#2c3e50",
        "body_size":       17,
        "body_x":          0.35,  "body_y":   1.45,
        "body_w":          12.6,  "body_h":   5.7,
        "body_align":      "left",
        "accent":  "#1e3a6e",
        "accent2": "#2563eb",
        "decor": [
            # Full-width navy header band
            {"type": "rect", "x": 0.0, "y": 0.0, "w": 13.333, "h": 1.15,
             "fill": "#1e3a6e", "fill2": "#2d5a9e", "angle": 0, "border": None},
            # Bottom thin line
            {"type": "rect", "x": 0.0, "y": 7.32, "w": 13.333, "h": 0.18,
             "fill": "#1e3a6e", "fill2": None, "angle": 0, "border": None},
            # Left margin accent
            {"type": "rect", "x": 0.0, "y": 1.15, "w": 0.1, "h": 6.17,
             "fill": "#2563eb", "fill2": "#1e3a6e", "angle": 90, "border": None},
        ],
    },

    # ── Sunset ──── startup / creative purple-pink ───────────────────────────
    "sunset": {
        "bg":              "#0f0520",
        "title_color":     "#f472b6",
        "title_size":      46,
        "title_font":      "Calibri",
        "title_bold":      True,
        "title_x":         0.55,  "title_y":  1.0,
        "title_w":         12.2,  "title_h":  1.7,
        "title_align":     "left",
        "subtitle_color":  "#e2e8f0",
        "subtitle_size":   24,
        "subtitle_x":      0.55,  "subtitle_y": 2.75,
        "subtitle_w":      12.2,  "subtitle_h": 1.0,
        "subtitle_align":  "left",
        "body_color":      "#c4b5fd",
        "body_size":       19,
        "body_x":          0.55,  "body_y":   2.0,
        "body_w":          12.2,  "body_h":   5.0,
        "body_align":      "left",
        "accent":  "#ec4899",
        "accent2": "#a855f7",
        "decor": [
            # Top gradient bar
            {"type": "rect", "x": 0.0, "y": 0.0, "w": 13.333, "h": 0.09,
             "fill": "#ec4899", "fill2": "#a855f7", "angle": 0, "border": None},
            # Bottom gradient bar
            {"type": "rect", "x": 0.0, "y": 7.41, "w": 13.333, "h": 0.09,
             "fill": "#a855f7", "fill2": "#ec4899", "angle": 0, "border": None},
            # Bottom-right glow circle
            {"type": "oval", "x": 11.7, "y": 5.45, "w": 1.6, "h": 1.6,
             "fill": "#a855f7", "fill2": "#0f0520", "angle": 135, "border": None},
            # Top-left small accent
            {"type": "oval", "x": 0.2,  "y": 0.18, "w": 0.55, "h": 0.55,
             "fill": "#ec4899", "fill2": None, "angle": 0, "border": None},
        ],
    },

    # ── Default (fallback) ──────────────────────────────────────────────────
    "default": {
        "bg":              "#1a1a2e",
        "title_color":     "#3498db",
        "title_size":      44,
        "title_font":      "Calibri",
        "title_bold":      True,
        "title_x":         0.5,   "title_y":  0.8,
        "title_w":         12.33, "title_h":  1.8,
        "title_align":     "center",
        "subtitle_color":  "#ffffff",
        "subtitle_size":   26,
        "subtitle_x":      0.5,   "subtitle_y": 2.7,
        "subtitle_w":      12.33, "subtitle_h": 1.2,
        "subtitle_align":  "center",
        "body_color":      "#cccccc",
        "body_size":       18,
        "body_x":          0.5,   "body_y":   1.8,
        "body_w":          12.33, "body_h":   5.2,
        "body_align":      "left",
        "accent":  "#3498db",
        "accent2": "#2980b9",
        "decor": [],
    },
}


def get_theme(name: str) -> dict:
    """Return the theme dict for *name*, falling back to 'default'."""
    return THEMES.get(name.lower(), THEMES["default"])
