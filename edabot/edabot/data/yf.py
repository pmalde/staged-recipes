from __future__ import annotations

from datetime import datetime, timedelta
from typing import Any, Dict, Optional

import pandas as pd
import yfinance as yf

from edabot.utils.cache import CacheKey, get_or_set_json


DEFAULT_TTL_SECONDS = 60 * 15  # 15 minutes


def fetch_equity_history(ticker: str, period: str = "1y", interval: str = "1d", ttl_seconds: int = DEFAULT_TTL_SECONDS) -> pd.DataFrame:
    key = CacheKey("equity_history", f"{ticker}_{period}_{interval}")

    def compute() -> Dict[str, Any]:
        t = yf.Ticker(ticker)
        hist = t.history(period=period, interval=interval, auto_adjust=False)
        hist = hist.reset_index()
        return {"data": hist.to_dict(orient="list")}

    payload = get_or_set_json(key, ttl_seconds, compute)
    df = pd.DataFrame(payload["data"])
    return df


def fetch_options_chain(ticker: str, expiration: Optional[str] = None, ttl_seconds: int = DEFAULT_TTL_SECONDS) -> Dict[str, pd.DataFrame]:
    key_name = f"{ticker}_{expiration or 'all'}"
    key = CacheKey("options_chain", key_name)

    def compute() -> Dict[str, Any]:
        t = yf.Ticker(ticker)
        expirations = t.options
        res: Dict[str, Any] = {"expirations": expirations, "chains": {}}
        to_fetch = [expiration] if expiration else list(expirations)
        for exp in to_fetch:
            try:
                chain = t.option_chain(exp)
            except Exception:
                continue
            res["chains"][exp] = {
                "calls": chain.calls.to_dict(orient="list"),
                "puts": chain.puts.to_dict(orient="list"),
            }
        return res

    payload = get_or_set_json(key, ttl_seconds, compute)
    chains: Dict[str, pd.DataFrame] = {}
    for exp, ch in payload["chains"].items():
        chains[exp] = {
            "calls": pd.DataFrame(ch["calls"]),
            "puts": pd.DataFrame(ch["puts"]),
        }
    return {"expirations": payload["expirations"], "chains": chains}
