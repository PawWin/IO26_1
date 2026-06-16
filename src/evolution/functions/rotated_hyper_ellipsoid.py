from __future__ import annotations

from .base import BenchmarkFunction, validate_vector


def evaluate(vector: list[float]) -> float:
    validate_vector(vector)
    total = 0.0
    running_sum = 0.0
    for value in vector:
        running_sum += value * value
        total += running_sum
    return total


FUNCTION = BenchmarkFunction(
    name="rotated_hyper_ellipsoid",
    lower_bound=-65.536,
    upper_bound=65.536,
    evaluate=evaluate,
)

