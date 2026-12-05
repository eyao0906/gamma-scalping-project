"""Exact-transition geometric Brownian motion path generation."""

from __future__ import annotations

from collections.abc import Iterator

import numpy as np
from numpy.typing import NDArray


def iter_gbm_path_batches(
    S0: float,
    sigma_r: float,
    T: float,
    n_paths: int,
    n_steps: int,
    rng: np.random.Generator,
    batch_size: int = 512,
) -> Iterator[tuple[int, NDArray[np.float64]]]:
    """Yield batches of exact GBM paths and their first row index."""
    if S0 <= 0 or sigma_r <= 0 or T <= 0 or n_paths <= 0 or n_steps <= 0 or batch_size <= 0:
        raise ValueError("Prices, volatility, maturity, counts, and batch size must be positive")
    dt = T / n_steps
    drift = -0.5 * sigma_r**2 * dt
    diffusion = sigma_r * np.sqrt(dt)
    for start in range(0, n_paths, batch_size):
        count = min(batch_size, n_paths - start)
        log_increments = rng.standard_normal((count, n_steps), dtype=np.float64)
        log_increments *= diffusion
        log_increments += drift
        np.cumsum(log_increments, axis=1, out=log_increments)
        paths = np.empty((count, n_steps + 1), dtype=np.float64)
        paths[:, 0] = S0
        paths[:, 1:] = S0 * np.exp(log_increments)
        yield start, paths


def simulate_gbm_paths(
    S0: float,
    sigma_r: float,
    T: float,
    n_paths: int,
    n_steps: int,
    rng: np.random.Generator,
) -> NDArray[np.float64]:
    """Return a complete path matrix, primarily for small validation samples."""
    batches = [batch for _, batch in iter_gbm_path_batches(S0, sigma_r, T, n_paths, n_steps, rng, n_paths)]
    return batches[0]