from __future__ import annotations

from random import Random

from evolution.functions.base import BenchmarkFunction, validate_dimensions
from evolution.individual import IterationStats, Population, build_stats, clip_vector, random_vector


def _evaluate_population(function: BenchmarkFunction, population: Population) -> list[float]:
    return [function.evaluate(individual) for individual in population]


def _tournament_select(population: Population, fitness_values: list[float], tournament_size: int, rng: Random) -> list[float]:
    selected_indexes = rng.sample(range(len(population)), tournament_size)
    winner_index = min(selected_indexes, key=lambda index: fitness_values[index])
    return list(population[winner_index])


def _crossover(parent_a: list[float], parent_b: list[float], rng: Random) -> list[float]:
    child = []
    for gene_a, gene_b in zip(parent_a, parent_b):
        alpha = rng.random()
        child.append(alpha * gene_a + (1.0 - alpha) * gene_b)
    return child


def _mutate(
    vector: list[float],
    mutation_rate: float,
    mutation_sigma: float,
    lower_bound: float,
    upper_bound: float,
    rng: Random,
) -> list[float]:
    mutated = []
    for value in vector:
        if rng.random() < mutation_rate:
            value += rng.gauss(0.0, mutation_sigma)
        mutated.append(value)
    return clip_vector(mutated, lower_bound, upper_bound)


def run_ae(
    function: BenchmarkFunction,
    dimensions: int,
    iterations: int,
    population_size: int,
    seed: int | None = None,
    elite_size: int | None = None,
    tournament_size: int = 3,
    crossover_rate: float = 0.9,
    mutation_rate: float | None = None,
    mutation_sigma: float | None = None,
) -> list[IterationStats]:
    validate_dimensions(dimensions)
    if iterations < 0:
        raise ValueError("Iterations must be non-negative.")
    if population_size < 2:
        raise ValueError("AE population size must be at least 2.")

    rng = Random(seed)
    forced_elite_size = 0 if elite_size is None else min(max(0, elite_size), population_size)
    tournament_size = min(max(1, tournament_size), population_size)
    mutation_rate = mutation_rate if mutation_rate is not None else 1.0 / dimensions
    search_range = function.upper_bound - function.lower_bound
    mutation_sigma = mutation_sigma if mutation_sigma is not None else 0.1 * search_range

    population = [
        random_vector(dimensions, function.lower_bound, function.upper_bound, rng)
        for _ in range(population_size)
    ]
    fitness_values = _evaluate_population(function, population)
    history = [build_stats(0, population, fitness_values)]

    for iteration in range(1, iterations + 1):
        parents = [
            _tournament_select(population, fitness_values, tournament_size, rng)
            for _ in range(population_size)
        ]
        paired_parents = list(parents)
        rng.shuffle(paired_parents)

        children: Population = []
        for parent_a, parent_b in zip(parents, paired_parents):
            if rng.random() < crossover_rate:
                child = _crossover(parent_a, parent_b, rng)
            else:
                child = list(parent_a)
            children.append(
                _mutate(
                    child,
                    mutation_rate,
                    mutation_sigma,
                    function.lower_bound,
                    function.upper_bound,
                    rng,
                )
            )

        children_fitness = _evaluate_population(function, children)
        combined_population = population + children
        combined_fitness = fitness_values + children_fitness
        survivor_indexes = sorted(range(len(combined_population)), key=lambda index: combined_fitness[index])[:population_size]
        if forced_elite_size:
            elite_indexes = sorted(range(population_size), key=lambda index: fitness_values[index])[:forced_elite_size]
            elite_index_set = set(elite_indexes)
            survivor_indexes = elite_indexes + [
                index
                for index in survivor_indexes
                if index not in elite_index_set
            ][: population_size - forced_elite_size]

        population = [list(combined_population[index]) for index in survivor_indexes]
        fitness_values = [combined_fitness[index] for index in survivor_indexes]
        history.append(build_stats(iteration, population, fitness_values))

    return history
