from __future__ import annotations

from .base import BenchmarkFunction, validate_vector


def evaluate(vector: list[float]) -> float:
    validate_vector(vector)
    square_sum = sum(value * value for value in vector)
    weighted_sum = sum(0.5 * (index + 1) * value for index, value in enumerate(vector))
    return square_sum + weighted_sum**2 + weighted_sum**4


FUNCTION = BenchmarkFunction(
    name="zakharov",
    lower_bound=-5.0,
    upper_bound=10.0,
    surface_lower_bound=-10.0,
    surface_upper_bound=10.0,
    evaluate=evaluate,
)
