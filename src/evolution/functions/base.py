from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


MIN_DIMENSIONS = 2
MAX_DIMENSIONS_EXCLUSIVE = 50


@dataclass(frozen=True)
class BenchmarkFunction:
    name: str
    lower_bound: float
    upper_bound: float
    evaluate: Callable[[list[float]], float]
    surface_lower_bound: float | None = None
    surface_upper_bound: float | None = None
    surface_y_lower_bound: float | None = None
    surface_y_upper_bound: float | None = None
    surface_evaluate: Callable[[float, float], float] | None = None


def validate_vector(vector: list[float]) -> None:
    dimensions = len(vector)
    if dimensions < MIN_DIMENSIONS or dimensions >= MAX_DIMENSIONS_EXCLUSIVE:
        raise ValueError(
            f"Dimension must satisfy {MIN_DIMENSIONS} <= n < {MAX_DIMENSIONS_EXCLUSIVE}, got {dimensions}."
        )


def validate_dimensions(dimensions: int) -> None:
    if dimensions < MIN_DIMENSIONS or dimensions >= MAX_DIMENSIONS_EXCLUSIVE:
        raise ValueError(
            f"Dimension must satisfy {MIN_DIMENSIONS} <= n < {MAX_DIMENSIONS_EXCLUSIVE}, got {dimensions}."
        )
