from __future__ import annotations

from typing import Dict, List, Optional

import pandas as pd
import plotly.graph_objects as go


def smile_plot(option_chain: pd.DataFrame, title: str = "Volatility Smile", iv_column: str = "impliedVolatility") -> go.Figure:
    df = option_chain.copy()
    if iv_column in df.columns:
        df["IV"] = df[iv_column]
    elif "IV" not in df.columns:
        raise ValueError("option_chain must include an IV column")
    if "strike" not in df.columns:
        raise ValueError("option_chain must include strike column")
    df = df.sort_values("strike")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df["strike"], y=df["IV"], mode="lines+markers", name="IV"))
    fig.update_layout(title=title, xaxis_title="Strike", yaxis_title="Implied Volatility")
    return fig


def term_structure_plot(exp_to_iv: Dict[str, float], title: str = "Term Structure") -> go.Figure:
    expiries = list(exp_to_iv.keys())
    ivs = [exp_to_iv[e] for e in expiries]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=expiries, y=ivs, mode="lines+markers", name="ATM IV"))
    fig.update_layout(title=title, xaxis_title="Expiration", yaxis_title="Implied Volatility")
    return fig


def surface_plot(surface_df: pd.DataFrame, title: str = "Vol Surface", x_col: str = "strike", y_col: str = "tenor", z_col: str = "IV") -> go.Figure:
    if not {x_col, y_col, z_col}.issubset(set(surface_df.columns)):
        missing = {x_col, y_col, z_col} - set(surface_df.columns)
        raise ValueError(f"surface_df missing columns: {missing}")
    fig = go.Figure(data=[go.Surface(z=surface_df.pivot_table(index=y_col, columns=x_col, values=z_col).values)])
    fig.update_layout(title=title, scene=dict(xaxis_title=x_col, yaxis_title=y_col, zaxis_title=z_col))
    return fig
