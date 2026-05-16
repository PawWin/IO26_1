from __future__ import annotations

import math

from .base import BenchmarkFunction, validate_vector


def evaluate(vector: list[float]) -> float:
    validate_vector(vector)
    dimensions = len(vector)
    return 10.0 * dimensions + sum(value * value - 10.0 * math.cos(2.0 * math.pi * value) for value in vector)


FUNCTION = BenchmarkFunction(
    name="rastrigin",
    lower_bound=-5.12,
    upper_bound=5.12,
    evaluate=evaluate,
)

