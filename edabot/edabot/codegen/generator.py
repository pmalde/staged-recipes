from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

import yaml

TEMPLATE = """
import pandas as pd
from edabot.data.yf import fetch_equity_history, fetch_options_chain
from edabot.analytics.black_scholes import BSInputs, black_scholes, implied_volatility
from edabot.viz.plots import smile_plot, term_structure_plot, surface_plot


def run():
    ticker = "{ticker}"
    period = "{period}"
    interval = "{interval}"

    hist = fetch_equity_history(ticker, period=period, interval=interval)
    chains = fetch_options_chain(ticker)

    print(f"History rows: {len(hist)}; expiries: {len(chains['expirations'])}")

if __name__ == "__main__":
    run()
"""


@dataclass
class Recipe:
    ticker: str
    period: str = "1y"
    interval: str = "1d"


def load_recipe(path: Path) -> Recipe:
    data: Dict[str, Any] = yaml.safe_load(path.read_text())
    return Recipe(
        ticker=data.get("ticker", "SPY"),
        period=data.get("period", "1y"),
        interval=data.get("interval", "1d"),
    )


def render_script(recipe: Recipe) -> str:
    return TEMPLATE.format(ticker=recipe.ticker, period=recipe.period, interval=recipe.interval)


def write_script(recipe_path: Path, out_path: Path) -> Path:
    recipe = load_recipe(recipe_path)
    code = render_script(recipe)
    out_path.write_text(code)
    return out_path
