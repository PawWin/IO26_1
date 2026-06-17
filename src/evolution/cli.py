from __future__ import annotations

import argparse
from pathlib import Path

from evolution.algorithms import run_ae, run_de
from evolution.functions import FUNCTIONS, get_function, validate_dimensions
from evolution.individual import IterationStats
from evolution.reporting import SummaryRow, summarize_runs, write_history_csv, write_summary_csv
from evolution.visualization import (
    SimulationReportEntry,
    write_3d_animation,
    write_3d_animation_report,
    write_convergence_plot,
    write_simulation_report,
)


def _seed_for(base_seed: int | None, repeat_index: int, algorithm_offset: int) -> int | None:
    if base_seed is None:
        return None
    return base_seed + repeat_index + algorithm_offset


def _function_names(selected: str) -> list[str]:
    if selected == "all":
        return list(FUNCTIONS)
    return [selected]


def _algorithm_names(selected: str) -> list[str]:
    if selected == "all":
        return ["ae", "de"]
    return [selected]


def _run_algorithm(
    algorithm: str,
    function_name: str,
    dimensions: int,
    iterations: int,
    population: int,
    seed: int | None,
) -> list[IterationStats]:
    function = get_function(function_name)
    if algorithm == "ae":
        return run_ae(function, dimensions, iterations, population, seed=seed)
    if algorithm == "de":
        return run_de(function, dimensions, iterations, population, seed=seed)
    raise ValueError(f"Unknown algorithm: {algorithm}")


def _print_summary_table(rows: list[SummaryRow]) -> None:
    by_function: dict[str, dict[str, SummaryRow]] = {}
    for row in rows:
        by_function.setdefault(row.function, {})[row.algorithm] = row

    print("Function                  Dimensions  AE best       DE best       Winner")
    print("-" * 73)
    for function_name in sorted(by_function):
        function_rows = by_function[function_name]
        ae = function_rows.get("ae")
        de = function_rows.get("de")
        if ae is None or de is None:
            continue
        winner = "AE" if ae.best_value < de.best_value else "DE" if de.best_value < ae.best_value else "tie"
        print(
            f"{function_name:<25} {ae.dimensions:<10} "
            f"{ae.best_value:<13.6g} {de.best_value:<13.6g} {winner}"
        )


def run_command(args: argparse.Namespace) -> None:
    validate_dimensions(args.dimensions)
    output_dir = Path(args.output)
    raw_dir = output_dir / "raw"
    plots_dir = output_dir / "plots"
    rows: list[SummaryRow] = []

    for function_name in _function_names(args.function):
        per_algorithm_histories: dict[str, list[list[IterationStats]]] = {"ae": [], "de": []}
        first_histories: dict[str, list[IterationStats]] = {}

        for algorithm in ("ae", "de"):
            for repeat_index in range(args.repeats):
                seed = _seed_for(args.seed, repeat_index, 0 if algorithm == "ae" else 10_000)
                history = _run_algorithm(
                    algorithm,
                    function_name,
                    args.dimensions,
                    args.iterations,
                    args.population,
                    seed,
                )
                per_algorithm_histories[algorithm].append(history)
                if repeat_index == 0:
                    first_histories[algorithm] = history
                    seed_label = "none" if seed is None else str(seed)
                    csv_path = raw_dir / f"{function_name}_{args.dimensions}d_{algorithm}_seed{seed_label}.csv"
                    write_history_csv(csv_path, history)

            rows.append(
                summarize_runs(
                    function_name,
                    args.dimensions,
                    algorithm,
                    per_algorithm_histories[algorithm],
                    _seed_for(args.seed, 0, 0 if algorithm == "ae" else 10_000),
                )
            )

        convergence_path = plots_dir / f"{function_name}_{args.dimensions}d_convergence.html"
        write_convergence_plot(
            convergence_path,
            function_name,
            args.dimensions,
            first_histories["ae"],
            first_histories["de"],
        )

    write_summary_csv(output_dir / "summary.csv", rows)
    _print_summary_table(rows)
    print(f"\nResults written to: {output_dir}")


def simulate_command(args: argparse.Namespace) -> None:
    animation_dimensions = 3
    fitness_dimensions = 2
    functions = _function_names(args.function)
    algorithms = _algorithm_names(args.algorithm)
    output_is_file = args.output is not None and len(functions) == 1 and len(algorithms) == 1
    report_entries: list[SimulationReportEntry] = []
    report_dir = Path(args.output) if args.output is not None and not output_is_file else Path("results") / "animations"

    for function_name in functions:
        function = get_function(function_name)
        for algorithm in algorithms:
            history = _run_algorithm(
                algorithm,
                function_name,
                animation_dimensions,
                args.iterations,
                args.population,
                args.seed,
            )
            fitness_history = _run_algorithm(
                algorithm,
                function_name,
                fitness_dimensions,
                args.iterations,
                args.population,
                args.seed,
            )
            report_entries.append(
                SimulationReportEntry(
                    algorithm=algorithm,
                    function=function,
                    history=history,
                    surface_resolution=args.surface_resolution,
                    fitness_history=fitness_history,
                    fitness_dimensions=fitness_dimensions,
                    animation_dimensions=animation_dimensions,
                )
            )
            if output_is_file:
                output_path = Path(args.output)
                write_3d_animation_report(
                    output_path,
                    history,
                    algorithm,
                    function,
                    args.surface_resolution,
                    fitness_history,
                    fitness_dimensions,
                )
                print(f"Simulation report written to: {output_path}")
            else:
                seed_label = "none" if args.seed is None else str(args.seed)
                output_path = report_dir / f"{function_name}_{algorithm}_3d_seed{seed_label}.html"
                write_3d_animation(
                    output_path,
                    history,
                    algorithm,
                    function,
                    args.surface_resolution,
                )
                print(f"Animation written to: {output_path}")

    if not output_is_file:
        report_path = report_dir / "simulation_report.html"
        write_simulation_report(report_path, report_entries)
        print(f"Simulation report written to: {report_path}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manual AE and DE benchmark runner.")
    subparsers = parser.add_subparsers(dest="command", required=True)
    function_choices = ["all", *sorted(FUNCTIONS)]

    run_parser = subparsers.add_parser("run", help="Run AE and DE experiments.")
    run_parser.add_argument("--function", choices=function_choices, default="all")
    run_parser.add_argument("--dimensions", type=int, default=10)
    run_parser.add_argument("--iterations", type=int, default=200)
    run_parser.add_argument("--population", type=int, default=50)
    run_parser.add_argument("--repeats", type=int, default=10)
    run_parser.add_argument("--seed", type=int)
    run_parser.add_argument("--output", default="results")
    run_parser.set_defaults(handler=run_command)

    simulate_parser = subparsers.add_parser("simulate", help="Generate a Plotly.js 3D population animation.")
    simulate_parser.add_argument("--algorithm", choices=["all", "ae", "de"], default="de")
    simulate_parser.add_argument("--function", choices=function_choices, default="rastrigin")
    simulate_parser.add_argument("--iterations", type=int, default=100)
    simulate_parser.add_argument("--population", type=int, default=40)
    simulate_parser.add_argument("--seed", type=int)
    simulate_parser.add_argument("--output")
    simulate_parser.add_argument("--surface-resolution", type=int, default=55)
    simulate_parser.set_defaults(handler=simulate_command)

    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.iterations < 0:
        parser.error("--iterations must be non-negative")
    if args.population < 4:
        parser.error("--population must be at least 4")
    if getattr(args, "repeats", 1) < 1:
        parser.error("--repeats must be at least 1")
    if getattr(args, "surface_resolution", 55) < 5:
        parser.error("--surface-resolution must be at least 5")
    args.handler(args)
