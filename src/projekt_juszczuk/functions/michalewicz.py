from __future__ import annotations

import math

from .base import BenchmarkFunction, validate_vector


def evaluate(vector: list[float], m: int = 10) -> float:
    validate_vector(vector)
    total = 0.0
    for index, value in enumerate(vector, start=1):
        total += math.sin(value) * (math.sin(index * value * value / math.pi) ** (2 * m))
    return -total


FUNCTION = BenchmarkFunction(
    name="michalewicz",
    lower_bound=0.0,
    upper_bound=math.pi,
    evaluate=evaluate,
)

