from __future__ import annotations

from dataclasses import dataclass
from typing import Callable


MIN_DIMENSIONS = 3
MAX_DIMENSIONS_EXCLUSIVE = 50


@dataclass(frozen=True)
class BenchmarkFunction:
    name: str
    lower_bound: float
    upper_bound: float
    evaluate: Callable[[list[float]], float]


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

