from __future__ import annotations

import csv
import json
from pathlib import Path

from projekt_juszczuk.individual import IterationStats


def write_history_csv(path: Path, history: list[IterationStats]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=["iteration", "best", "average", "worst", "best_vector"])
        writer.writeheader()
        for stats in history:
            writer.writerow(
                {
                    "iteration": stats.iteration,
                    "best": stats.best,
                    "average": stats.average,
                    "worst": stats.worst,
                    "best_vector": json.dumps(stats.best_vector),
                }
            )

