from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

from projekt_juszczuk.individual import IterationStats


@dataclass(frozen=True)
class SummaryRow:
    function: str
    dimensions: int
    algorithm: str
    repeats: int
    best_value: float
    mean_final_value: float
    worst_final_value: float
    seed_start: int | None


def summarize_runs(
    function_name: str,
    dimensions: int,
    algorithm: str,
    histories: list[list[IterationStats]],
    seed_start: int | None,
) -> SummaryRow:
    final_values = [history[-1].best for history in histories]
    return SummaryRow(
        function=function_name,
        dimensions=dimensions,
        algorithm=algorithm,
        repeats=len(histories),
        best_value=min(final_values),
        mean_final_value=sum(final_values) / len(final_values),
        worst_final_value=max(final_values),
        seed_start=seed_start,
    )


def write_summary_csv(path: Path, rows: list[SummaryRow]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "function",
                "dimensions",
                "algorithm",
                "repeats",
                "best_value",
                "mean_final_value",
                "worst_final_value",
                "seed_start",
            ],
        )
        writer.writeheader()
        for row in rows:
            writer.writerow(row.__dict__)

