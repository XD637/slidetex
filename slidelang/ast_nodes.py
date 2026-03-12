"""
SlideLang AST Node Definitions
-------------------------------
Every element in a .stex / .slide file maps to one of these dataclasses.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Optional


@dataclass
class Variable:
    """A CSS-like variable declaration: $name: value"""
    name: str
    value: str


@dataclass
class StyleDict:
    """Parsed inline style attributes for any block."""
    font_size: Optional[int] = None      # pt
    color: Optional[str] = None          # hex  e.g. #3498db
    bold: bool = False
    italic: bool = False
    underline: bool = False
    align: Optional[str] = None          # left | center | right | None (theme default)
    bg: Optional[str] = None             # background fill for the block (card style)
    radius: Optional[float] = None       # border radius for shapes/cards
    shadow: bool = False                 # drop shadow effect
    x: Optional[float] = None            # inches
    y: Optional[float] = None            # inches
    w: Optional[float] = None            # inches
    h: Optional[float] = None            # inches
    extra: dict[str, str] = field(default_factory=dict)


@dataclass
class TextBlock:
    """@title / @subtitle / @body"""
    kind: str                  # "title" | "subtitle" | "body"
    text: str                  # raw text (may be multiline)
    style: StyleDict = field(default_factory=StyleDict)


@dataclass
class ImageBlock:
    """@image src="..." x=... y=... w=... h=..."""
    src: str
    x: float = 1.0
    y: float = 1.0
    w: float = 4.0
    h: float = 3.0


@dataclass
class ShapeBlock:
    """@shape type=rect|oval x=... y=... w=... h=... fill=... border=..."""
    shape_type: str = "rect"   # rect | oval
    x: float = 1.0
    y: float = 1.0
    w: float = 3.0
    h: float = 1.5
    fill: Optional[str] = None
    border: Optional[str] = None
    opacity: float = 1.0
    shadow: bool = False
    radius: Optional[float] = None


@dataclass
class NotesBlock:
    """@notes — speaker notes text"""
    text: str


@dataclass
class SlideDecl:
    """@slide — a single slide with all its child blocks"""
    theme: str = "default"
    layout: str = "blank"
    bg: Optional[str] = None        # hex color or image path
    children: list[Any] = field(default_factory=list)


@dataclass
class Document:
    """Root AST node — the whole .stex/.slide file"""
    variables: dict[str, str] = field(default_factory=dict)
    slides: list[SlideDecl] = field(default_factory=list)
