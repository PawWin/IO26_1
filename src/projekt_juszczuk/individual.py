from __future__ import annotations

from dataclasses import dataclass
from random import Random


Vector = list[float]
Population = list[Vector]


@dataclass
class IterationStats:
    iteration: int
    best: float
    average: float
    worst: float
    best_vector: Vector
    population: Population
    fitness_values: list[float]


def random_vector(dimensions: int, lower_bound: float, upper_bound: float, rng: Random) -> Vector:
    return [rng.uniform(lower_bound, upper_bound) for _ in range(dimensions)]


def clip_vector(vector: Vector, lower_bound: float, upper_bound: float) -> Vector:
    return [min(max(value, lower_bound), upper_bound) for value in vector]


def build_stats(
    iteration: int,
    population: Population,
    fitness_values: list[float],
) -> IterationStats:
    best_index = min(range(len(population)), key=lambda index: fitness_values[index])
    best = fitness_values[best_index]
    worst = max(fitness_values)
    average = sum(fitness_values) / len(fitness_values)
    return IterationStats(
        iteration=iteration,
        best=best,
        average=average,
        worst=worst,
        best_vector=list(population[best_index]),
        population=[list(individual) for individual in population],
        fitness_values=list(fitness_values),
    )

