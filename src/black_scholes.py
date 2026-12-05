"""Zero-rate, zero-dividend Black-Scholes call functions."""

from __future__ import annotations

import numpy as np
from numpy.typing import ArrayLike, NDArray
from scipy.special import ndtr


def _inputs(S: ArrayLike, K: ArrayLike, tau: ArrayLike, sigma: ArrayLike) -> tuple[NDArray, NDArray, NDArray, NDArray]:
    spot, strike, time, vol = np.broadcast_arrays(
        np.asarray(S, dtype=np.float64),
        np.asarray(K, dtype=np.float64),
        np.asarray(tau, dtype=np.float64),
        np.asarray(sigma, dtype=np.float64),
    )
    if not all(np.all(np.isfinite(value)) for value in (spot, strike, time, vol)):
        raise ValueError("Black-Scholes inputs must be finite")
    if np.any(spot <= 0) or np.any(strike <= 0) or np.any(time < 0) or np.any(vol <= 0):
        raise ValueError("Require S, K, sigma > 0 and tau >= 0")
    return spot, strike, time, vol


def bs_call_price(S: ArrayLike, K: ArrayLike, tau: ArrayLike, sigma: ArrayLike) -> NDArray:
    """Return the call price, using intrinsic value at maturity."""
    spot, strike, time, vol = _inputs(S, K, tau, sigma)
    root_time = np.sqrt(np.maximum(time, np.finfo(np.float64).tiny))
    d1 = (np.log(spot / strike) + 0.5 * vol**2 * time) / (vol * root_time)
    d2 = d1 - vol * root_time
    price = spot * ndtr(d1) - strike * ndtr(d2)
    return np.where(time == 0, np.maximum(spot - strike, 0.0), price)


def bs_call_delta(S: ArrayLike, K: ArrayLike, tau: ArrayLike, sigma: ArrayLike) -> NDArray:
    """Return the call delta; at maturity the ATM convention is zero."""
    spot, strike, time, vol = _inputs(S, K, tau, sigma)
    root_time = np.sqrt(np.maximum(time, np.finfo(np.float64).tiny))
    d1 = (np.log(spot / strike) + 0.5 * vol**2 * time) / (vol * root_time)
    return np.where(time == 0, (spot > strike).astype(np.float64), ndtr(d1))


def bs_call_gamma(S: ArrayLike, K: ArrayLike, tau: ArrayLike, sigma: ArrayLike) -> NDArray:
    """Return the call gamma, defined as zero at maturity."""
    spot, strike, time, vol = _inputs(S, K, tau, sigma)
    root_time = np.sqrt(np.maximum(time, np.finfo(np.float64).tiny))
    d1 = (np.log(spot / strike) + 0.5 * vol**2 * time) / (vol * root_time)
    gamma = np.exp(-0.5 * d1**2) / (spot * vol * root_time * np.sqrt(2.0 * np.pi))
    return np.where(time == 0, 0.0, gamma)


def cash_gamma(S: ArrayLike, K: ArrayLike, tau: ArrayLike, sigma: ArrayLike) -> NDArray:
    """Return cash gamma, 0.5 * S^2 * gamma."""
    spot = np.asarray(S, dtype=np.float64)
    return 0.5 * spot**2 * bs_call_gamma(S, K, tau, sigma)


def trade_notional(S0: float, K: float, T: float, sigma_i: float, target: float = 1000.0) -> float:
    """Scale the position so initial cash gamma equals ``target``."""
    if not np.isfinite(target) or target <= 0:
        raise ValueError("target must be finite and positive")
    return float(target / cash_gamma(S0, K, T, sigma_i))