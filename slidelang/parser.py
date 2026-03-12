"""
SlideLang Parser
-----------------
Consumes the Token list produced by the Lexer and builds a typed AST
(`Document` containing `SlideDecl` nodes and their children).

Variable substitution ($name → value) is applied to all attribute values
and text content during this phase.
"""
from __future__ import annotations
import os
import re
from typing import Optional

from .lexer import lex, Token, TT
from .ast_nodes import (
    Document, SlideDecl, TextBlock, ImageBlock,
    ShapeBlock, NotesBlock, StyleDict, Variable,
)


# ──────────────────────────────────────────────────────────────────────────────
#  Helpers
# ──────────────────────────────────────────────────────────────────────────────

def _substitute(text: str, variables: dict[str, str]) -> str:
    """Replace $varname references in *text* with their resolved values."""
    def _repl(m: re.Match) -> str:
        return variables.get(m.group(1), m.group(0))
    return re.sub(r'\$([a-zA-Z_]\w*)', _repl, text)


def _sub_attrs(raw: dict[str, str], variables: dict[str, str]) -> dict[str, str]:
    return {k: _substitute(v, variables) for k, v in raw.items()}


def _bool(val: str) -> bool:
    return val.lower() in ("true", "yes", "1", "on")


def _float(val: str, default: float = 0.0) -> float:
    try:
        return float(val)
    except (ValueError, TypeError):
        return default


def _int(val: str, default: int = 18) -> int:
    try:
        return int(val)
    except (ValueError, TypeError):
        return default


# ──────────────────────────────────────────────────────────────────────────────
#  Style builder
# ──────────────────────────────────────────────────────────────────────────────

def _build_style(attrs: dict[str, str]) -> StyleDict:
    return StyleDict(
        font_size=_int(attrs.get("font-size", ""), 24),
        color=attrs.get("color"),
        bold=_bool(attrs.get("bold", "false")),
        italic=_bool(attrs.get("italic", "false")),
        underline=_bool(attrs.get("underline", "false")),
        align=attrs.get("align"),
        bg=attrs.get("bg"),
        radius=_float(attrs.get("radius", ""), None) if "radius" in attrs else None,
        shadow=_bool(attrs.get("shadow", "false")),
        x=_float(attrs.get("x", ""), None) if "x" in attrs else None,
        y=_float(attrs.get("y", ""), None) if "y" in attrs else None,
        w=_float(attrs.get("w", ""), None) if "w" in attrs else None,
        h=_float(attrs.get("h", ""), None) if "h" in attrs else None,
        extra={k: v for k, v in attrs.items()
               if k not in {"font-size", "color", "bold", "italic",
                            "underline", "align", "x", "y", "w", "h",
                            "bg", "radius", "shadow"}},
    )


# ──────────────────────────────────────────────────────────────────────────────
#  Parser
# ──────────────────────────────────────────────────────────────────────────────

class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens: list[Token]):
        self._tokens = tokens
        self._pos = 0
        self._variables: dict[str, str] = {}

    # ── navigation ──────────────────────────────────────────────────────────

    def _peek(self) -> Token:
        return self._tokens[self._pos]

    def _advance(self) -> Token:
        tok = self._tokens[self._pos]
        self._pos += 1
        return tok

    def _at_end(self) -> bool:
        return self._peek().kind == TT.EOF

    def _skip_blanks(self) -> None:
        while not self._at_end() and self._peek().kind in (TT.BLANK, TT.COMMENT):
            self._advance()

    # ── text accumulation ────────────────────────────────────────────────────

    def _collect_text(self) -> str:
        """Collect consecutive TEXT_LINE tokens into a single string."""
        lines: list[str] = []
        while not self._at_end() and self._peek().kind == TT.TEXT_LINE:
            lines.append(self._advance().value)
        return "\n".join(lines)

    # ── block parsers ────────────────────────────────────────────────────────

    def _parse_text_block(self, tok: Token) -> TextBlock:
        attrs = _sub_attrs(tok.attrs, self._variables)
        style = _build_style(attrs)
        # Collect any immediately following indented text lines
        text = _substitute(self._collect_text(), self._variables)
        return TextBlock(kind=tok.value, text=text, style=style)

    def _parse_image_block(self, tok: Token) -> ImageBlock:
        attrs = _sub_attrs(tok.attrs, self._variables)
        return ImageBlock(
            src=attrs.get("src", ""),
            x=_float(attrs.get("x", "1")),
            y=_float(attrs.get("y", "1")),
            w=_float(attrs.get("w", "4")),
            h=_float(attrs.get("h", "3")),
        )

    def _parse_shape_block(self, tok: Token) -> ShapeBlock:
        attrs = _sub_attrs(tok.attrs, self._variables)
        return ShapeBlock(
            shape_type=attrs.get("type", "rect"),
            x=_float(attrs.get("x", "1")),
            y=_float(attrs.get("y", "1")),
            w=_float(attrs.get("w", "3")),
            h=_float(attrs.get("h", "1.5")),
            fill=attrs.get("fill"),
            border=attrs.get("border"),
            opacity=_float(attrs.get("opacity", "1.0")),
            shadow=_bool(attrs.get("shadow", "false")),
            radius=_float(attrs.get("radius", ""), None) if "radius" in attrs else None,
        )

    def _parse_notes_block(self) -> NotesBlock:
        text = _substitute(self._collect_text(), self._variables)
        return NotesBlock(text=text)

    # ── slide parser ─────────────────────────────────────────────────────────

    def _parse_slide(self, tok: Token) -> SlideDecl:
        attrs = _sub_attrs(tok.attrs, self._variables)
        slide = SlideDecl(
            theme=attrs.get("theme", "default"),
            layout=attrs.get("layout", "blank"),
            bg=attrs.get("bg"),
        )

        while not self._at_end():
            self._skip_blanks()
            if self._at_end():
                break
            peek = self._peek()

            # End of this slide
            if peek.kind == TT.SLIDE_SEP:
                self._advance()
                break

            # Another @slide starts a new slide — don't consume it
            if peek.kind == TT.DIRECTIVE and peek.value == "slide":
                break

            # Child directives
            if peek.kind == TT.DIRECTIVE:
                child_tok = self._advance()
                name = child_tok.value
                if name in ("title", "subtitle", "body"):
                    slide.children.append(self._parse_text_block(child_tok))
                elif name == "image":
                    slide.children.append(self._parse_image_block(child_tok))
                elif name == "shape":
                    slide.children.append(self._parse_shape_block(child_tok))
                elif name == "notes":
                    slide.children.append(self._parse_notes_block())
                else:
                    # Unknown directive — skip
                    self._collect_text()
                continue

            # Orphan text lines — skip
            self._advance()

        return slide

    # ── document parser ──────────────────────────────────────────────────────

    def parse(self) -> Document:
        doc = Document()

        while not self._at_end():
            self._skip_blanks()
            if self._at_end():
                break
            tok = self._advance()

            if tok.kind == TT.VAR_DECL:
                val = _substitute(tok.attrs["value"], self._variables)
                self._variables[tok.value] = val
                doc.variables[tok.value] = val

            elif tok.kind == TT.DIRECTIVE and tok.value == "slide":
                doc.slides.append(self._parse_slide(tok))

            elif tok.kind == TT.SLIDE_SEP:
                pass  # bare separator between slides — ignore

            # comments / blanks already skipped by _skip_blanks

        return doc


# ──────────────────────────────────────────────────────────────────────────────
#  Public API
# ──────────────────────────────────────────────────────────────────────────────

def parse(source: str) -> Document:
    """Parse *source* (a .stex / .slide string) and return a `Document` AST."""
    tokens = lex(source)
    return Parser(tokens).parse()


def parse_file(path: str | os.PathLike) -> Document:
    """Convenience: read *path* and parse it."""
    path = str(path)
    ext = os.path.splitext(path)[1].lower()
    if ext not in (".stex", ".slide"):
        raise ValueError(
            f"Unsupported file extension '{ext}'. Use .stex or .slide"
        )
    with open(path, encoding="utf-8") as fh:
        return parse(fh.read())
