from __future__ import annotations

from pathlib import Path

import typer
from rich import print

from edabot.codegen.generator import write_script

app = typer.Typer(add_completion=False, no_args_is_help=True)


@app.command()
def codegen(recipe: str = typer.Option(..., '--recipe', '-r', help='Path to YAML recipe'),
           out: str = typer.Option('scripts/generated.py', '--out', '-o', help='Output script path')):
    """Generate a runnable analysis script from a YAML recipe."""
    recipe_path = Path(recipe)
    out_path = Path(out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    write_script(recipe_path, out_path)
    print(f"[green]Generated[/green] {out_path} from {recipe_path}")


@app.callback()
def main():
    """EDABot - Equity Derivatives Analytics Bot"""
    return
