# ⧉ SlideLang

> **Write slides in plain text. Compile to PowerPoint.**
> Like `pdflatex` — but for presentations.

```
slidelang compile deck.stex -o deck.pptx
slidelang preview deck.stex
```

---

## Install

```powershell
pip install -e .
# or just
pip install -r requirements.txt
```

---

## File Format

SlideLang supports two extensions: **`.stex`** and **`.slide`**

```stex
# Variables (CSS-like)
$primary:  #3498db
$dark:     #1a1a2e

# ── Slide 1 ──────────────────────────────────────────────────
@slide theme=dark bg=$dark

@title color=$primary font-size=52 bold=true align=center
  My Presentation Title

@subtitle color=#ffffff font-size=26 align=center
  A tagline goes here

@notes
  Greet the audience. Mention coffee.

---

# ── Slide 2 ──────────────────────────────────────────────────
@slide bg=#ffffff

@title color=#2c3e50 font-size=36 bold=true
  Features

@body color=#333333 font-size=20
  - Point one
  - Point two
  - Point three

@image src=diagram.png x=8.0 y=1.5 w=4.5 h=4.0

@shape type=oval x=0.5 y=5.8 w=1.5 h=1.5 fill=$primary border=#ffffff

---

# ── Slide 3 ──────────────────────────────────────────────────
@slide bg=$dark

@title color=$primary font-size=44 bold=true align=center
  Thank You!
```

---

## Syntax Reference

### Variables
```
$name: value
```
Reference anywhere with `$name`.

### Slide Declaration
```
@slide [theme=dark|light] [layout=blank] [bg=#hex|image.jpg]
```
Separate slides with `---` or `===`.

### Text Blocks
| Directive  | Description         |
|------------|---------------------|
| `@title`   | Large heading       |
| `@subtitle`| Secondary heading   |
| `@body`    | Body / bullet text  |

**Common style attributes:**

| Attribute   | Example          |
|-------------|------------------|
| `font-size` | `font-size=32`   |
| `color`     | `color=#3498db`  |
| `bold`      | `bold=true`      |
| `italic`    | `italic=true`    |
| `align`     | `align=center`   |
| `x y w h`  | `x=1 y=2 w=6 h=2` (inches) |

Text goes on the **next line(s)**, indented or not:
```
@body color=#333 font-size=18
  First line
  Second line
```

### Image
```
@image src="path/to/img.png" x=1 y=1 w=4 h=3
```

### Shape
```
@shape type=rect|oval x=... y=... w=... h=... fill=#hex border=#hex
```

### Notes
```
@notes
  Speaker notes here. Not visible in the final slide.
```

---

## CLI

```
Usage: slidelang [OPTIONS] COMMAND [ARGS]...

Commands:
  compile  Compile a .stex/.slide file to .pptx
  preview  Launch a live HTML preview server

slidelang compile deck.stex -o deck.pptx --verbose
slidelang preview deck.stex --port 5000
```

---

## Live Preview

```powershell
slidelang preview examples/demo.stex
# Open http://localhost:5000
```

The preview server:
- Shows an HTML approximation of each slide
- Hot-reloads every 2 seconds when your file changes
- Slide thumbnail sidebar + keyboard navigation (← →)

---

## Run Tests

```powershell
pip install pytest
pytest tests/ -v
```

---

## License

MIT
