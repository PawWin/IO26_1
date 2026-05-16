from __future__ import annotations

from .base import BenchmarkFunction, validate_vector


def evaluate(vector: list[float]) -> float:
    validate_vector(vector)
    total = 0.0
    for left, right in zip(vector, vector[1:]):
        total += 100.0 * (right - left * left) ** 2 + (1.0 - left) ** 2
    return total


FUNCTION = BenchmarkFunction(
    name="rosenbrock",
    lower_bound=-5.0,
    upper_bound=10.0,
    evaluate=evaluate,
)

