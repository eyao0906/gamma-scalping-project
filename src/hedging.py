"""Exact discrete short-call delta-hedging P&L and costs."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from .black_scholes import bs_call_delta, bs_call_price


def hedge_paths(
    prices: NDArray[np.float64],
    K: float,
    T: float,
    sigma_i: float,
    spread: float,
) -> dict[str, NDArray[np.float64]]:
    """Evaluate exact terminal P&L; return all quantities per option unit."""
    if prices.ndim != 2 or prices.shape[1] < 2 or not np.all(np.isfinite(prices)) or np.any(prices <= 0):
        raise ValueError("prices must be a finite positive (paths, time points) matrix")
    if K <= 0 or T <= 0 or sigma_i <= 0 or spread < 0:
        raise ValueError("Require K, T, sigma_i > 0 and spread >= 0")

    n_steps = prices.shape[1] - 1
    times_to_maturity = T * (1.0 - np.arange(n_steps, dtype=np.float64) / n_steps)
    deltas = bs_call_delta(prices[:, :-1], K, times_to_maturity[None, :], sigma_i)
    terminal_prices = prices[:, -1]
    terminal_delta = (terminal_prices > K).astype(np.float64)
    premium = bs_call_price(prices[:, 0], K, T, sigma_i)
    payoff = np.maximum(terminal_prices - K, 0.0)
    gross = premium - payoff + np.sum(deltas * np.diff(prices, axis=1), axis=1)

    half_spread = spread / 2.0
    opening = half_spread * prices[:, 0] * np.abs(deltas[:, 0])
    if n_steps > 1:
        rebalancing = np.sum(
            prices[:, 1:-1] * np.abs(np.diff(deltas, axis=1)), axis=1
        )
    else:
        rebalancing = np.zeros(prices.shape[0], dtype=np.float64)
    rebalancing += terminal_prices * np.abs(terminal_delta - deltas[:, -1])
    rebalancing *= half_spread
    total_cost = opening + rebalancing
    net = gross - total_cost
    return {
        "terminal_price": terminal_prices,
        "gross_pnl": gross,
        "opening_cost": opening,
        "rebalancing_cost": rebalancing,
        "total_cost": total_cost,
        "net_pnl": net,
    }