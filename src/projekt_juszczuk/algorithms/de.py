from __future__ import annotations

from random import Random

from projekt_juszczuk.functions.base import BenchmarkFunction, validate_dimensions
from projekt_juszczuk.individual import IterationStats, Population, build_stats, clip_vector, random_vector


def _evaluate_population(function: BenchmarkFunction, population: Population) -> list[float]:
    return [function.evaluate(individual) for individual in population]


def run_de(
    function: BenchmarkFunction,
    dimensions: int,
    iterations: int,
    population_size: int,
    seed: int | None = None,
    differential_weight: float = 0.8,
    crossover_rate: float = 0.9,
) -> list[IterationStats]:
    validate_dimensions(dimensions)
    if iterations < 0:
        raise ValueError("Iterations must be non-negative.")
    if population_size < 4:
        raise ValueError("DE population size must be at least 4.")

    rng = Random(seed)
    population = [
        random_vector(dimensions, function.lower_bound, function.upper_bound, rng)
        for _ in range(population_size)
    ]
    fitness_values = _evaluate_population(function, population)
    history = [build_stats(0, population, fitness_values)]

    for iteration in range(1, iterations + 1):
        next_population: Population = []
        next_fitness_values: list[float] = []

        for target_index, target in enumerate(population):
            candidates = [index for index in range(population_size) if index != target_index]
            a_index, b_index, c_index = rng.sample(candidates, 3)
            a = population[a_index]
            b = population[b_index]
            c = population[c_index]

            mutant = [
                a_gene + differential_weight * (b_gene - c_gene)
                for a_gene, b_gene, c_gene in zip(a, b, c)
            ]
            mutant = clip_vector(mutant, function.lower_bound, function.upper_bound)

            forced_index = rng.randrange(dimensions)
            trial = []
            for gene_index in range(dimensions):
                if rng.random() < crossover_rate or gene_index == forced_index:
                    trial.append(mutant[gene_index])
                else:
                    trial.append(target[gene_index])

            trial_fitness = function.evaluate(trial)
            if trial_fitness <= fitness_values[target_index]:
                next_population.append(trial)
                next_fitness_values.append(trial_fitness)
            else:
                next_population.append(list(target))
                next_fitness_values.append(fitness_values[target_index])

        population = next_population
        fitness_values = next_fitness_values
        history.append(build_stats(iteration, population, fitness_values))

    return history

