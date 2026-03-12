"""
SlideLang CLI
--------------
Usage:
    slidelang compile <input.stex|input.slide> -o <output.pptx>
    slidelang preview <input.stex|input.slide> [--port 5000]
"""
import sys
import click
from pathlib import Path


@click.group()
@click.version_option("0.1.0", prog_name="slidelang")
def main():
    """SlideLang — compile .stex/.slide files to PowerPoint."""
    pass


@main.command()
@click.argument("input_file", type=click.Path(exists=True, dir_okay=False))
@click.option("-o", "--output", default=None,
              help="Output .pptx path (default: same name as input)")
@click.option("--verbose", "-v", is_flag=True, help="Verbose output")
def compile(input_file: str, output: str | None, verbose: bool):
    """Compile INPUT_FILE (.stex or .slide) to a .pptx presentation."""
    from .parser import parse_file
    from .renderer import render

    src = Path(input_file)
    ext = src.suffix.lower()
    if ext not in (".stex", ".slide"):
        click.echo(
            click.style(
                f"✗  Unsupported extension '{ext}'. Use .stex or .slide",
                fg="red",
            ),
            err=True,
        )
        sys.exit(1)

    out_path = Path(output) if output else src.with_suffix(".pptx")

    click.echo(click.style(f"⚙  Parsing   {src}", fg="cyan"))
    try:
        doc = parse_file(src)
    except Exception as exc:
        click.echo(click.style(f"✗  Parse error: {exc}", fg="red"), err=True)
        sys.exit(1)

    if verbose:
        click.echo(f"   Variables: {doc.variables}")
        click.echo(f"   Slides:    {len(doc.slides)}")
        for i, s in enumerate(doc.slides):
            click.echo(f"   Slide {i+1}: bg={s.bg!r}  blocks={len(s.children)}")

    click.echo(click.style(f"⚙  Rendering {out_path}", fg="cyan"))
    try:
        render(doc, out_path, source_path=src)
    except Exception as exc:
        click.echo(click.style(f"✗  Render error: {exc}", fg="red"), err=True)
        sys.exit(1)

    click.echo(click.style(
        f"✓  Done! → {out_path}  ({len(doc.slides)} slide(s))",
        fg="green", bold=True,
    ))


@main.command()
@click.argument("input_file", type=click.Path(exists=True, dir_okay=False))
@click.option("--port", "-p", default=5000, show_default=True,
              help="Port for the preview server")
@click.option("--host", default="127.0.0.1", show_default=True)
def preview(input_file: str, port: int, host: str):
    """Launch a live HTML preview server for INPUT_FILE."""
    from .preview import create_app

    src = Path(input_file)
    click.echo(click.style(
        f"🌐  Preview server → http://{host}:{port}   (Ctrl+C to stop)",
        fg="cyan", bold=True,
    ))
    app = create_app(str(src))
    app.run(host=host, port=port, debug=False, use_reloader=False)
