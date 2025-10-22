from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal, Tuple

from scipy.stats import norm


OptionType = Literal["call", "put"]


@dataclass(frozen=True)
class BSInputs:
    spot: float
    strike: float
    time_to_expiry: float  # in years
    rate: float  # continuously compounded risk-free rate
    vol: float  # annualized volatility
    dividend_yield: float = 0.0


@dataclass(frozen=True)
class BSOutputs:
    price: float
    delta: float
    gamma: float
    vega: float
    theta: float
    rho: float


def _d1_d2(spot: float, strike: float, t: float, r: float, vol: float, q: float) -> Tuple[float, float]:
    if vol <= 0 or t <= 0 or spot <= 0 or strike <= 0:
        return float("nan"), float("nan")
    numerator = math.log(spot / strike) + (r - q + 0.5 * vol * vol) * t
    denom = vol * math.sqrt(t)
    d1 = numerator / denom
    d2 = d1 - vol * math.sqrt(t)
    return d1, d2


def black_scholes(option_type: OptionType, inputs: BSInputs) -> BSOutputs:
    s, k, t, r, sigma, q = (
        inputs.spot,
        inputs.strike,
        inputs.time_to_expiry,
        inputs.rate,
        inputs.vol,
        inputs.dividend_yield,
    )
    d1, d2 = _d1_d2(s, k, t, r, sigma, q)
    if option_type == "call":
        price = s * math.exp(-q * t) * norm.cdf(d1) - k * math.exp(-r * t) * norm.cdf(d2)
        delta = math.exp(-q * t) * norm.cdf(d1)
        rho = k * t * math.exp(-r * t) * norm.cdf(d2)
    else:
        price = k * math.exp(-r * t) * norm.cdf(-d2) - s * math.exp(-q * t) * norm.cdf(-d1)
        delta = -math.exp(-q * t) * norm.cdf(-d1)
        rho = -k * t * math.exp(-r * t) * norm.cdf(-d2)
    gamma = math.exp(-q * t) * norm.pdf(d1) / (s * sigma * math.sqrt(t)) if s > 0 and sigma > 0 and t > 0 else float("nan")
    vega = s * math.exp(-q * t) * norm.pdf(d1) * math.sqrt(t) / 100.0 if t > 0 else float("nan")
    theta_part = (
        -(s * norm.pdf(d1) * sigma * math.exp(-q * t)) / (2 * math.sqrt(t))
        - r * k * math.exp(-r * t) * (norm.cdf(d2) if option_type == "call" else norm.cdf(-d2))
        + q * s * math.exp(-q * t) * (norm.cdf(d1) if option_type == "call" else -norm.cdf(-d1))
    )
    theta = theta_part / 365.0
    return BSOutputs(price=price, delta=delta, gamma=gamma, vega=vega, theta=theta, rho=rho)


def implied_volatility(option_type: OptionType, market_price: float, inputs: BSInputs, tol: float = 1e-6, max_iter: int = 100) -> float:
    low, high = 1e-6, 5.0
    for _ in range(max_iter):
        mid = 0.5 * (low + high)
        guess = BSInputs(
            spot=inputs.spot,
            strike=inputs.strike,
            time_to_expiry=inputs.time_to_expiry,
            rate=inputs.rate,
            vol=mid,
            dividend_yield=inputs.dividend_yield,
        )
        price = black_scholes(option_type, guess).price
        if abs(price - market_price) < tol:
            return mid
        if price > market_price:
            high = mid
        else:
            low = mid
    return 0.5 * (low + high)
