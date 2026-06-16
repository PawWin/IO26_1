from __future__ import annotations

from .base import BenchmarkFunction, validate_vector


def evaluate(vector: list[float]) -> float:
    validate_vector(vector)
    total = 0.0
    for left, right in zip(vector, vector[1:]):
        total += 100.0 * (right - left * left) ** 2 + (1.0 - left) ** 2
    return total


def evaluate_surface(x1: float, x2: float) -> float:
    return 100.0 * (x2 - x1 * x1) ** 2 + (1.0 - x1) ** 2


FUNCTION = BenchmarkFunction(
    name="rosenbrock",
    lower_bound=-5.0,
    upper_bound=10.0,
    surface_lower_bound=-10.0,
    surface_upper_bound=10.0,
    surface_y_lower_bound=-6.0,
    surface_y_upper_bound=6.0,
    evaluate=evaluate,
    surface_evaluate=evaluate_surface,
)
