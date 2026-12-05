"""Reconstruction of Sepp's diffusion Sharpe approximation."""

from __future__ import annotations

import numpy as np
from scipy.optimize import minimize_scalar


def analytical_metrics(
    frequency: float,
    coefficients: dict[str, float],
    notional: float,
    T: float,
) -> dict[str, float]:
    """Evaluate the published coefficient approximation in trade-notional units."""
    if frequency <= 0 or notional <= 0 or T <= 0:
        raise ValueError("frequency, notional, and T must be positive")
    u, c, p, f = (coefficients[key] for key in ("u", "c", "p", "f"))
    mean_net = notional * (u - c * np.sqrt(frequency))
    mean_rebalancing_cost = notional * c * np.sqrt(frequency)
    std = notional * np.sqrt(p / frequency + f)
    return {
        "frequency": float(frequency),
        "mean_net_pnl": float(mean_net),
        "mean_rebalancing_cost": float(mean_rebalancing_cost),
        "std_net_pnl": float(std),
        "sharpe_ratio": float(mean_net / (std * np.sqrt(T))),
    }


def optimize_analytical(
    coefficients: dict[str, float], notional: float, T: float, max_frequency: float = 10000.0
) -> dict[str, float | int]:
    """Find the bounded continuous and best integer analytical frequencies."""
    objective = lambda value: -analytical_metrics(value, coefficients, notional, T)["sharpe_ratio"]
    result = minimize_scalar(objective, bounds=(1.0, max_frequency), method="bounded")
    integer_grid = np.arange(1, int(max_frequency) + 1, dtype=np.float64)
    integer_sharpes = np.array([analytical_metrics(n, coefficients, notional, T)["sharpe_ratio"] for n in integer_grid])
    best_integer = int(integer_grid[int(np.argmax(integer_sharpes))])
    u, c = coefficients["u"], coefficients["c"]
    return {
        "continuous_frequency": float(result.x),
        "continuous_sharpe": float(-result.fun),
        "best_integer_frequency": best_integer,
        "best_integer_sharpe": float(np.max(integer_sharpes)),
        "simplified_frequency_f_zero": float((u / (2.0 * c)) ** 2),
    }