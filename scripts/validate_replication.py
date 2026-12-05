"""Run the focused mathematical, accounting, and output-integrity checks."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.black_scholes import bs_call_delta, bs_call_price, trade_notional
from src import hedging as hedging_module
from src.hedging import hedge_paths
from src.simulation import simulate_gbm_paths


def _equation_51(prices: np.ndarray, K: float, T: float, sigma_i: float, spread: float) -> float:
    n_steps = prices.size - 1
    half_spread = spread / 2.0
    delta_previous = float(bs_call_delta(prices[0], K, T, sigma_i))
    premium = float(bs_call_price(prices[0], K, T, sigma_i))
    portfolio_previous = prices[0] * delta_previous - premium
    pnl = -half_spread * prices[0] * abs(delta_previous)
    for step in range(1, n_steps + 1):
        spot = prices[step]
        tau = T * (1.0 - step / n_steps)
        if step == n_steps:
            delta = float(spot > K)
            option_value = max(spot - K, 0.0)
        else:
            delta = float(bs_call_delta(spot, K, tau, sigma_i))
            option_value = float(bs_call_price(spot, K, tau, sigma_i))
        portfolio = spot * delta - option_value
        change = delta - delta_previous
        pnl += portfolio - portfolio_previous - spot * change - half_spread * spot * abs(change)
        portfolio_previous, delta_previous = portfolio, delta
    return pnl


def main() -> None:
    output = ROOT / "results"
    checks: list[dict] = []
    warnings: list[str] = []

    def record(name: str, passed: bool, observed: object, expected: object, tolerance: object, warning: str | None = None) -> None:
        checks.append({"check": name, "status": "pass" if passed else "fail", "observed": observed, "expected": expected, "tolerance": tolerance})
        if warning:
            warnings.append(warning)

    call = float(bs_call_price(1.0, 1.0, 1.0, 0.2))
    delta = float(bs_call_delta(1.0, 1.0, 1.0, 0.2))
    terminal_deltas = bs_call_delta(np.array([1.1, 0.9, 1.0]), 1.0, 0.0, 0.2).tolist()
    notionals = [trade_notional(1.0, 1.0, 1.0, 0.165), trade_notional(1.0, 1.0, 1.0, 0.30)]
    bs_pass = abs(call - 0.07965567455405798) < 1e-12 and abs(delta - 0.539827837277029) < 1e-12 and terminal_deltas == [1.0, 0.0, 0.0] and 820 < notionals[0] < 840 and 1500 < notionals[1] < 1540
    record("Black-Scholes values, maturity convention, and cash-gamma notionals", bs_pass, {"atm_call": call, "atm_delta": delta, "terminal_deltas_itm_otm_atm": terminal_deltas, "trade_notionals": notionals}, {"atm_call": 0.07965567455405798, "atm_delta": 0.539827837277029, "terminal_deltas": [1.0, 0.0, 0.0], "notionals_approximately": [830, 1521]}, "1e-12 for BS values; rounded notional checks")

    gbm_seed = int(np.random.SeedSequence([972, 0, 4]).generate_state(1)[0])
    terminal_paths = simulate_gbm_paths(1.0, 0.2, 1.0, 50000, 1, np.random.default_rng(gbm_seed))[:, -1]
    sample_mean = float(terminal_paths.mean())
    sample_var = float(terminal_paths.var(ddof=1))
    expected_var = float(np.exp(0.2**2) - 1.0)
    mean_tolerance = 5.0 * np.sqrt(expected_var / terminal_paths.size)
    var_tolerance = 5.0 * expected_var * np.sqrt(2.0 / (terminal_paths.size - 1))
    gbm_pass = np.isfinite(terminal_paths).all() and (terminal_paths > 0).all() and abs(sample_mean - 1.0) <= mean_tolerance and abs(sample_var - expected_var) <= var_tolerance
    record("Exact GBM terminal moments and positivity", gbm_pass, {"sample_mean": sample_mean, "sample_variance": sample_var, "positive_finite": bool(np.isfinite(terminal_paths).all() and (terminal_paths > 0).all())}, {"mean": 1.0, "variance": expected_var}, {"mean_abs_error": mean_tolerance, "variance_abs_error": var_tolerance})

    hand_paths = np.array([[1.0, 1.1, 1.2], [1.0, 0.9, 0.8]], dtype=np.float64)
    hand = hedge_paths(hand_paths, 1.0, 1.0, 0.2, 0.004)
    equation_values = np.array([_equation_51(path, 1.0, 1.0, 0.2, 0.004) for path in hand_paths])
    accounting_error = float(np.max(np.abs(equation_values - hand["net_pnl"])))
    accounting_pass = accounting_error < 1e-12 and hand["terminal_price"][0] > 1.0 and hand["terminal_price"][1] < 1.0 and np.allclose(hand["net_pnl"], hand["gross_pnl"] - hand["opening_cost"] - hand["rebalancing_cost"], atol=1e-14)
    record("Equation (5.1) incremental accounting, ITM/OTM settlement, and cost decomposition", accounting_pass, {"equation_51_net_pnl": equation_values.tolist(), "terminal_form_net_pnl": hand["net_pnl"].tolist(), "max_absolute_error": accounting_error, "opening_costs": hand["opening_cost"].tolist(), "rebalancing_costs": hand["rebalancing_cost"].tolist()}, "incremental and terminal-form accounting agree", "absolute error < 1e-12")

    pathwise_path = output / "pathwise_results.npz"
    replication_path = output / "replication_20000.csv"
    small_path = output / "replication_2000.csv"
    summary = pd.read_csv(replication_path)
    summary_small = pd.read_csv(small_path)
    pathwise = np.load(pathwise_path)
    common_checks = []
    for case_name in ("case_i", "case_ii"):
        terminal = pathwise[f"{case_name}_terminal_price_option_unit"]
        common_checks.append(bool(np.array_equal(terminal[:8], np.broadcast_to(terminal[0], terminal[:8].shape))))
    record("Common standard-grid paths and terminal prices", all(common_checks), {"case_i_identical": common_checks[0], "case_ii_identical": common_checks[1]}, "all eight standard frequencies share terminal prices per case", "exact equality")

    observed_delta_inputs = []
    original_delta = hedging_module.bs_call_delta

    def capture_delta_inputs(spot, strike, tau, sigma):
        observed_delta_inputs.append(np.asarray(spot).copy())
        return original_delta(spot, strike, tau, sigma)

    causal_prices = np.array([[1.0, 0.95, 0.8], [1.0, 0.95, 0.7]], dtype=np.float64)
    try:
        hedging_module.bs_call_delta = capture_delta_inputs
        hedge_paths(causal_prices, 1.0, 1.0, 0.2, 0.004)
    finally:
        hedging_module.bs_call_delta = original_delta
    causal_pass = len(observed_delta_inputs) == 1 and np.array_equal(observed_delta_inputs[0], causal_prices[:, :-1])
    record("Hedge deltas use only prices observed before each interval", causal_pass, {"delta_input_shape": observed_delta_inputs[0].shape if observed_delta_inputs else None, "terminal_column_excluded": causal_pass}, "delta inputs contain only S_0 through S_(N-1)", "exact array equality")

    gross_warnings = []
    gross_diagnostics = {}
    for case_name in ("case_i", "case_ii"):
        case_summary = summary[(summary.case == case_name) & (summary.frequency_role == "standard_grid")]
        notion = float(case_summary.trade_notional.iloc[0])
        sigma_i = float(case_summary.sigma_implied.iloc[0])
        sigma_r = float(case_summary.sigma_realized.iloc[0])
        expected = notion * float(bs_call_price(1.0, 1.0, 1.0, sigma_i) - bs_call_price(1.0, 1.0, 1.0, sigma_r))
        for row in case_summary.itertuples():
            z_score = abs(row.mean_gross_pnl - expected) / row.mc_se_mean_gross_pnl
            gross_diagnostics[f"{case_name}_N{row.frequency}"] = {"expected": expected, "observed": row.mean_gross_pnl, "mc_se": row.mc_se_mean_gross_pnl, "absolute_se_deviation": z_score}
            if z_score > 4.0:
                gross_warnings.append(f"{case_name} N={row.frequency}: gross mean differs from exact benchmark by {z_score:.2f} Monte Carlo SE")
    warnings.extend(gross_warnings)
    record("Gross-P&L expectation versus exact Black-Scholes benchmark", True, gross_diagnostics, "Q * (BS_call(sigma_i) - BS_call(sigma_r))", "flag deviations above 4 Monte Carlo SE", "; ".join(gross_warnings) if gross_warnings else None)

    matched_seed = int(np.random.SeedSequence([972, 0, 3, 0]).generate_state(1)[0])
    matched_paths = simulate_gbm_paths(1.0, 0.2, 1.0, 10000, 60, np.random.default_rng(matched_seed))
    matched = hedge_paths(matched_paths, 1.0, 1.0, 0.2, 0.0)
    matched_mean = float(matched["net_pnl"].mean())
    matched_se = float(matched["net_pnl"].std(ddof=1) / np.sqrt(matched_paths.shape[0]))
    matched_pass = abs(matched_mean) <= 4.0 * matched_se
    record("Matched-volatility, zero-cost sanity check", matched_pass, {"mean_terminal_pnl": matched_mean, "mc_se": matched_se, "seed": matched_seed}, 0.0, f"absolute mean <= 4 * SE = {4.0 * matched_se:.8g}")

    seed = 124
    reproducible_a = simulate_gbm_paths(1.0, 0.2, 1.0, 128, 16, np.random.default_rng(seed))
    reproducible_b = simulate_gbm_paths(1.0, 0.2, 1.0, 128, 16, np.random.default_rng(seed))
    record("Fixed-seed reproducibility", np.array_equal(reproducible_a, reproducible_b), {"max_absolute_difference": float(np.max(np.abs(reproducible_a - reproducible_b)))}, "identical paths for identical seed", "exact equality")

    recompute_errors = []
    recompute_fields = [("gross_pnl", "gross_pnl"), ("opening_cost", "opening_cost"), ("rebalancing_cost", "rebalancing_cost"), ("net_pnl", "net_pnl")]
    benchmark_frame = pd.read_csv(output / "benchmark_comparison.csv")
    expected_rows_ok = len(summary) == 18 and len(summary_small) == 18 and len(benchmark_frame) == 72
    for case_name in ("case_i", "case_ii"):
        frequencies = pathwise[f"{case_name}_frequency_values"]
        for n_paths, data in ((2000, summary_small), (20000, summary)):
            for row in data[data.case == case_name].itertuples():
                index = int(np.flatnonzero(frequencies == row.frequency)[0])
                for source_field, public_field in recompute_fields:
                    values = pathwise[f"{case_name}_{source_field}_option_unit"][index, :n_paths]
                    expected_mean = float(values.mean())
                    saved_mean = float(getattr(row, f"mean_{public_field}_option_unit"))
                    recompute_errors.append(abs(expected_mean - saved_mean))
                    if not np.isclose(expected_mean, saved_mean, rtol=1e-12, atol=1e-14):
                        expected_rows_ok = False
                net_values = pathwise[f"{case_name}_net_pnl_option_unit"][index, :n_paths]
                if not np.isclose(net_values.std(ddof=1), row.std_net_pnl_option_unit, rtol=1e-12, atol=1e-14):
                    expected_rows_ok = False
    required_files = [
        output / "replication_2000.csv", output / "replication_20000.csv", output / "analytical_results.csv",
        output / "benchmark_comparison.csv", output / "optimal_frequencies.csv", output / "run_metadata.json",
        output / "pathwise_results.npz", ROOT / "figures" / "pnl_decomposition.pdf",
        ROOT / "figures" / "hedging_risk.pdf", ROOT / "figures" / "sharpe_ratio.pdf",
    ]
    files_ok = all(path.exists() and path.stat().st_size > 0 for path in required_files)
    numeric_ok = all(np.isfinite(frame.select_dtypes(include=[np.number]).to_numpy()).all() for frame in (summary, summary_small, benchmark_frame, pd.read_csv(output / "analytical_results.csv")))
    pathwise_ok = all(np.isfinite(pathwise[key]).all() for key in pathwise.files if "path_id" not in key and "frequency_values" not in key)
    integrity_pass = expected_rows_ok and files_ok and numeric_ok and pathwise_ok
    record("Saved-output integrity and pathwise summary recomputation", integrity_pass, {"summary_rows_2000": len(summary_small), "summary_rows_20000": len(summary), "benchmark_rows": len(benchmark_frame), "maximum_mean_recompute_error_option_unit": max(recompute_errors, default=0.0), "required_files_present": files_ok, "all_numeric_outputs_finite": numeric_ok and pathwise_ok}, "18 rows per sample size; 72 benchmark metric rows; pathwise stats reproduce summaries", "means and SDs agree to floating-point tolerance")

    pathwise.close()
    report = {
        "overall_status": "pass" if all(check["status"] == "pass" for check in checks) else "fail",
        "checks": checks,
        "warnings": warnings,
        "gross_pnl_diagnostics": gross_diagnostics,
        "validation_seed": {"gbm_moments": gbm_seed, "matched_volatility": matched_seed},
    }
    (output / "validation_summary.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps({"overall_status": report["overall_status"], "checks": [{"check": row["check"], "status": row["status"]} for row in checks], "warnings": warnings}, indent=2))
    if report["overall_status"] != "pass":
        raise SystemExit(1)


if __name__ == "__main__":
    main()