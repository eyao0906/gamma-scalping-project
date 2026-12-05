"""Run the fixed Sepp (2013) diffusion-model numerical replication."""

from __future__ import annotations

import csv
import json
import platform
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import scipy

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.analytics import analytical_metrics, optimize_analytical
from src.black_scholes import bs_call_price, trade_notional
from src.hedging import hedge_paths
from src.plotting import create_figures
from src.simulation import iter_gbm_path_batches


def _seed(master: int, case_index: int, role: str, frequency: int = 0) -> int:
    role_code = {"standard_grid": 1, "published_analytical_optimum": 2, "matched_volatility": 3}[role]
    return int(np.random.SeedSequence([master, case_index, role_code, frequency]).generate_state(1)[0])


def _evaluate_case(case_name: str, case: dict, case_index: int, config: dict) -> tuple[list[dict], dict, dict]:
    n_paths = max(config["sample_sizes"])
    standard_frequencies = config["frequencies"]
    optimum_frequency = config["published_analytic_optima"][case_name]
    frequencies = standard_frequencies + [optimum_frequency]
    notional = trade_notional(case["S0"], case["K"], case["T"], case["sigma_i"], config["notional_target_cash_gamma"])
    premium = float(bs_call_price(case["S0"], case["K"], case["T"], case["sigma_i"]))
    result_arrays = {
        name: np.empty((len(frequencies), n_paths), dtype=np.float64)
        for name in ("terminal_price", "gross_pnl", "opening_cost", "rebalancing_cost", "net_pnl")
    }
    seed_map = {}
    standard_seed = _seed(config["master_seed"], case_index, "standard_grid")
    seed_map["standard_grid"] = standard_seed
    rng = np.random.Generator(np.random.PCG64(standard_seed))
    for start, prices in iter_gbm_path_batches(case["S0"], case["sigma_r"], case["T"], n_paths, config["finest_steps"], rng, config["batch_size"]):
        stop = start + prices.shape[0]
        for row, frequency in enumerate(standard_frequencies):
            stride = config["finest_steps"] // frequency
            evaluation = hedge_paths(prices[:, ::stride], case["K"], case["T"], case["sigma_i"], case["spread"])
            for name in result_arrays:
                result_arrays[name][row, start:stop] = evaluation[name]

    opt_seed = _seed(config["master_seed"], case_index, "published_analytical_optimum", optimum_frequency)
    seed_map[f"published_analytical_optimum_{optimum_frequency}"] = opt_seed
    opt_rng = np.random.Generator(np.random.PCG64(opt_seed))
    opt_row = len(standard_frequencies)
    for start, prices in iter_gbm_path_batches(case["S0"], case["sigma_r"], case["T"], n_paths, optimum_frequency, opt_rng, config["batch_size"]):
        stop = start + prices.shape[0]
        evaluation = hedge_paths(prices, case["K"], case["T"], case["sigma_i"], case["spread"])
        for name in result_arrays:
            result_arrays[name][opt_row, start:stop] = evaluation[name]

    rows = []
    roles = ["standard_grid"] * len(standard_frequencies) + ["published_analytical_optimum"]
    seeds = [standard_seed] * len(standard_frequencies) + [opt_seed]
    for row, (frequency, frequency_role, seed) in enumerate(zip(frequencies, roles, seeds)):
        for sample_size in config["sample_sizes"]:
            values = {name: arr[row, :sample_size] for name, arr in result_arrays.items()}
            count = values["net_pnl"].size
            means = {name: float(np.mean(value)) for name, value in values.items() if name != "terminal_price"}
            std_gross = float(np.std(values["gross_pnl"], ddof=1))
            std_net = float(np.std(values["net_pnl"], ddof=1))
            total_cost = values["opening_cost"] + values["rebalancing_cost"]
            metrics = {
                "case": case_name,
                "model": "diffusion",
                "strategy": "time_based",
                "frequency": frequency,
                "frequency_role": frequency_role,
                "n_paths": sample_size,
                "seed": seed,
                "sigma_implied": case["sigma_i"],
                "sigma_realized": case["sigma_r"],
                "spread": case["spread"],
                "effective_cost_rate": case["spread"] / 2.0,
                "trade_notional": notional,
                "initial_premium_option_unit": premium,
                "initial_premium": premium * notional,
            }
            for name in ("gross_pnl", "opening_cost", "rebalancing_cost", "net_pnl"):
                metrics[f"mean_{name}_option_unit"] = means[name]
                metrics[f"mean_{name}"] = means[name] * notional
            metrics["mean_total_cost_option_unit"] = float(np.mean(total_cost))
            metrics["mean_total_cost"] = metrics["mean_total_cost_option_unit"] * notional
            metrics["std_gross_pnl_option_unit"] = std_gross
            metrics["std_gross_pnl"] = std_gross * notional
            metrics["std_net_pnl_option_unit"] = std_net
            metrics["std_net_pnl"] = std_net * notional
            metrics["sharpe_ratio"] = means["net_pnl"] / (std_net * np.sqrt(case["T"]))
            metrics["mc_se_mean_gross_pnl_option_unit"] = std_gross / np.sqrt(count)
            metrics["mc_se_mean_gross_pnl"] = std_gross * notional / np.sqrt(count)
            metrics["mc_se_mean_net_pnl_option_unit"] = std_net / np.sqrt(count)
            metrics["mc_se_mean_net_pnl"] = std_net * notional / np.sqrt(count)
            rows.append(metrics)

    pathwise = {
        f"{case_name}_frequency_values": np.asarray(frequencies, dtype=np.int64),
        f"{case_name}_path_id": np.arange(n_paths, dtype=np.int64),
        **{f"{case_name}_{name}_option_unit": array for name, array in result_arrays.items()},
    }
    return rows, pathwise, {"trade_notional": notional, "initial_premium": premium, "seeds": seed_map}


def main() -> None:
    started = time.perf_counter()
    config_path = ROOT / "config" / "experiment.json"
    config = json.loads(config_path.read_text(encoding="utf-8"))
    output_dir = ROOT / "results"
    output_dir.mkdir(exist_ok=True)
    figure_dir = ROOT / "figures"
    benchmark_dir = ROOT / "references" / "benchmarks"
    benchmark2 = pd.read_csv(benchmark_dir / "sepp_table2_diffusion.csv", dtype={"published_value": str})

    summary_rows, pathwise, case_meta = [], {}, {}
    for index, (case_name, case) in enumerate(config["cases"].items(), start=1):
        rows, arrays, meta = _evaluate_case(case_name, case, index, config)
        summary_rows.extend(rows)
        pathwise.update(arrays)
        case_meta[case_name] = {**meta, "parameters": case}
    summary = pd.DataFrame(summary_rows)
    summary_2000 = summary[summary.n_paths == 2000].copy()
    summary_20000 = summary[summary.n_paths == 20000].copy()
    summary_2000.to_csv(output_dir / "replication_2000.csv", index=False, float_format="%.17g")
    summary_20000.to_csv(output_dir / "replication_20000.csv", index=False, float_format="%.17g")
    np.savez_compressed(output_dir / "pathwise_results.npz", **pathwise)

    coefficients = {}
    for case_name in config["cases"]:
        coefficients[case_name] = {
            row.parameter: float(row.published_value) / 100.0
            for row in benchmark2[benchmark2.case == case_name].itertuples()
            if row.parameter in {"u", "c", "p", "f"}
        }
    analytical_rows = []
    for case_name, case in config["cases"].items():
        frequencies = np.unique(np.concatenate((np.geomspace(5, 3000, 500).astype(int), config["frequencies"], [config["published_analytic_optima"][case_name]])))
        for frequency in frequencies:
            metrics = analytical_metrics(int(frequency), coefficients[case_name], case_meta[case_name]["trade_notional"], case["T"])
            role = "standard_grid" if int(frequency) in config["frequencies"] else "published_analytical_optimum" if int(frequency) == config["published_analytic_optima"][case_name] else "fine_curve"
            analytical_rows.append({"case": case_name, "frequency_role": role, **metrics})
    analytical = pd.DataFrame(analytical_rows)
    analytical.to_csv(output_dir / "analytical_results.csv", index=False, float_format="%.17g")

    benchmark_rows, optimal_rows = [], []
    for case_name in config["cases"]:
        table_path = benchmark_dir / ("sepp_table3_case1.csv" if case_name == "case_i" else "sepp_table5_case2.csv")
        source_table = pd.read_csv(table_path, dtype=str)
        source_coeff = coefficients[case_name]
        notional = case_meta[case_name]["trade_notional"]
        optimum_row = benchmark2[(benchmark2.case == case_name) & (benchmark2.parameter == "N_star")].iloc[0]
        reconstructed_opt = optimize_analytical(source_coeff, notional, config["cases"][case_name]["T"])
        tested_mc = summary_20000[(summary_20000.case == case_name) & (summary_20000.frequency_role == "standard_grid")]
        best_tested = tested_mc.loc[tested_mc.sharpe_ratio.idxmax()]
        mc_at_pub = summary_20000[(summary_20000.case == case_name) & (summary_20000.frequency == int(optimum_row.published_value))].iloc[0]
        table2_sharpe = float(benchmark2[(benchmark2.case == case_name) & (benchmark2.parameter == "S_N_star")].published_value.iloc[0])
        optimal_rows.append({
            "case": case_name,
            "published_analytical_frequency": int(optimum_row.published_value),
            "published_analytical_sharpe_table2": table2_sharpe,
            "reconstructed_continuous_frequency": reconstructed_opt["continuous_frequency"],
            "reconstructed_continuous_sharpe": reconstructed_opt["continuous_sharpe"],
            "reconstructed_best_integer_frequency": reconstructed_opt["best_integer_frequency"],
            "reconstructed_best_integer_sharpe": reconstructed_opt["best_integer_sharpe"],
            "simplified_f_zero_frequency": reconstructed_opt["simplified_frequency_f_zero"],
            "best_replicated_standard_frequency_20000": int(best_tested.frequency),
            "best_replicated_standard_sharpe_20000": float(best_tested.sharpe_ratio),
            "replicated_mc_sharpe_at_published_analytical_frequency_20000": float(mc_at_pub.sharpe_ratio),
        })
        metric_columns = {
            "pnl": ("analytic_pnl", "mc_pnl", "mean_net_pnl"),
            "vol": ("analytic_vol", "mc_vol", "std_net_pnl"),
            "costs": ("analytic_costs", "mc_costs", "mean_rebalancing_cost"),
            "sharpe": ("analytic_sharpe", "mc_sharpe", "sharpe_ratio"),
        }
        for source in source_table.itertuples():
            frequency = int(source.frequency)
            analytic_value = analytical_metrics(frequency, source_coeff, notional, config["cases"][case_name]["T"])
            for metric, (analytic_col, mc_col, replication_col) in metric_columns.items():
                replicated = summary[(summary.case == case_name) & (summary.frequency == frequency)]
                rep2 = float(replicated[replicated.n_paths == 2000][replication_col].iloc[0])
                rep20 = float(replicated[replicated.n_paths == 20000][replication_col].iloc[0])
                published_mc = float(getattr(source, mc_col))
                benchmark_rows.append({
                    "case": case_name,
                    "frequency": frequency,
                    "frequency_label": source.frequency_label,
                    "metric": metric,
                    "published_analytic": float(getattr(source, analytic_col)),
                    "reconstructed_analytic": analytic_value[{"pnl": "mean_net_pnl", "vol": "std_net_pnl", "costs": "mean_rebalancing_cost", "sharpe": "sharpe_ratio"}[metric]],
                    "published_mc": published_mc,
                    "replicated_mc_2000": rep2,
                    "replicated_mc_20000": rep20,
                    "absolute_difference_from_published_mc": abs(rep20 - published_mc),
                })

    pd.DataFrame(benchmark_rows).to_csv(output_dir / "benchmark_comparison.csv", index=False, float_format="%.17g")
    pd.DataFrame(optimal_rows).to_csv(output_dir / "optimal_frequencies.csv", index=False, float_format="%.17g")
    expected_gross = {}
    for case_name, case in config["cases"].items():
        expected_gross[case_name] = case_meta[case_name]["trade_notional"] * float(
            bs_call_price(case["S0"], case["K"], case["T"], case["sigma_i"])
            - bs_call_price(case["S0"], case["K"], case["T"], case["sigma_r"])
        )
    create_figures(summary, analytical, pd.DataFrame(benchmark_rows), expected_gross, pd.DataFrame(optimal_rows), figure_dir)

    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True, timeout=3, check=True).stdout.strip()
    except (subprocess.SubprocessError, FileNotFoundError):
        commit = None
    metadata = {
        "run_date_utc": datetime.now(timezone.utc).isoformat(),
        "execution_seconds": time.perf_counter() - started,
        "python_version": platform.python_version(),
        "package_versions": {"numpy": np.__version__, "scipy": scipy.__version__, "pandas": pd.__version__},
        "matplotlib_version": __import__("matplotlib").__version__,
        "rng": config["rng"],
        "master_seed": config["master_seed"],
        "seed_allocation": {case: values["seeds"] for case, values in case_meta.items()},
        "sample_sizes": config["sample_sizes"],
        "model_parameters": config["cases"],
        "standard_frequencies": config["frequencies"],
        "published_analytical_optima": config["published_analytic_optima"],
        "trade_notional_convention": "Q=1000/(0.5*S0^2*BS_gamma); unrounded Q used; pathwise arrays per option unit",
        "trade_notionals": {case: values["trade_notional"] for case, values in case_meta.items()},
        "transaction_cost_convention": "spread/2 at opening and each delta adjustment, including maturity settlement delta",
        "maturity_delta_convention": "1 if S_T>K, 0 otherwise (ATM assigned 0)",
        "configuration_file": "config/experiment.json",
        "source_benchmark_files": [str(path.relative_to(ROOT)) for path in sorted(benchmark_dir.glob("*.csv"))],
        "git_commit": commit,
    }
    (output_dir / "run_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()