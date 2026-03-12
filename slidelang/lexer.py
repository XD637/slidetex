"""
SlideLang Lexer
----------------
Tokenises a .stex / .slide source file into a flat list of Token objects.
Each line is classified; multi-line text bodies are accumulated under their
parent directive via indented continuation lines.
"""
from __future__ import annotations
import re
from dataclasses import dataclass, field
from enum import Enum, auto


class TT(Enum):
    """Token types."""
    VAR_DECL    = auto()   # $name: value
    DIRECTIVE   = auto()   # @slide, @title, @body, …
    SLIDE_SEP   = auto()   # ---
    TEXT_LINE   = auto()   # indented content line
    COMMENT     = auto()   # # …
    BLANK       = auto()   # empty line
    EOF         = auto()


@dataclass
class Token:
    kind: TT
    value: str           # raw text / directive name
    attrs: dict[str, str] = field(default_factory=dict)   # parsed inline attrs
    lineno: int = 0


# ──────────────────────────────────────────────────────────────────────────────
#  Attribute parsing helpers
# ──────────────────────────────────────────────────────────────────────────────

# Matches:  key="val"  key='val'  key=val
_ATTR_RE = re.compile(
    r'(\w[\w-]*)='          # key
    r'(?:"([^"]*)"'         # double-quoted value
    r"|'([^']*)'"           # single-quoted value
    r'|([^\s"\']+))'        # bare value
)


def _parse_attrs(text: str) -> dict[str, str]:
    """Extract key=value pairs from an attribute string."""
    result: dict[str, str] = {}
    for m in _ATTR_RE.finditer(text):
        key = m.group(1)
        val = m.group(2) or m.group(3) or m.group(4) or ""
        result[key] = val
    return result


# ──────────────────────────────────────────────────────────────────────────────
#  Lexer
# ──────────────────────────────────────────────────────────────────────────────

DIRECTIVES = {
    "slide", "title", "subtitle", "body",
    "image", "shape", "notes",
}


def lex(source: str) -> list[Token]:
    """
    Tokenise *source* and return a list of Token objects.
    Variable references are NOT substituted here — the parser does that.
    """
    tokens: list[Token] = []

    for lineno, raw_line in enumerate(source.splitlines(), start=1):
        line = raw_line.rstrip()

        # blank line
        if not line.strip():
            tokens.append(Token(TT.BLANK, "", lineno=lineno))
            continue

        stripped = line.strip()

        # comment
        if stripped.startswith("#"):
            tokens.append(Token(TT.COMMENT, stripped[1:].strip(), lineno=lineno))
            continue

        # slide separator
        if stripped in {"---", "==="}:
            tokens.append(Token(TT.SLIDE_SEP, stripped, lineno=lineno))
            continue

        # variable declaration  $name: value
        var_match = re.match(r'^\s*\$(\w+)\s*:\s*(.+)$', line)
        if var_match:
            tokens.append(Token(
                TT.VAR_DECL,
                var_match.group(1),
                attrs={"value": var_match.group(2).strip()},
                lineno=lineno,
            ))
            continue

        # directive  @keyword [attrs…]
        dir_match = re.match(r'^\s*@(\w+)(.*)?$', line)
        if dir_match:
            name = dir_match.group(1).lower()
            attr_str = (dir_match.group(2) or "").strip()
            tokens.append(Token(
                TT.DIRECTIVE,
                name,
                attrs=_parse_attrs(attr_str),
                lineno=lineno,
            ))
            continue

        # indented text / continuation line
        if raw_line and (raw_line[0] in (" ", "\t") or not raw_line.startswith("@")):
            tokens.append(Token(TT.TEXT_LINE, stripped, lineno=lineno))
            continue

        # fallback — treat as text
        tokens.append(Token(TT.TEXT_LINE, stripped, lineno=lineno))

    tokens.append(Token(TT.EOF, "", lineno=len(source.splitlines()) + 1))
    return tokens
