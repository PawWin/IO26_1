from __future__ import annotations

import pytest

from projekt_juszczuk.algorithms import run_ae, run_de
from projekt_juszczuk.functions import get_function


@pytest.mark.parametrize("runner", [run_ae, run_de])
def test_algorithm_history_shape_and_stats(runner) -> None:
    function = get_function("rastrigin")
    history = runner(function, dimensions=3, iterations=5, population_size=12, seed=123)

    assert len(history) == 6
    for stats in history:
        assert stats.best <= stats.average <= stats.worst
        assert len(stats.population) == 12
        assert len(stats.fitness_values) == 12


@pytest.mark.parametrize("runner", [run_ae, run_de])
def test_algorithm_keeps_individuals_inside_bounds(runner) -> None:
    function = get_function("zakharov")
    history = runner(function, dimensions=5, iterations=5, population_size=12, seed=123)

    for stats in history:
        for individual in stats.population:
            assert all(function.lower_bound <= value <= function.upper_bound for value in individual)


@pytest.mark.parametrize("runner", [run_ae, run_de])
def test_same_seed_is_repeatable(runner) -> None:
    function = get_function("rotated_hyper_ellipsoid")
    left = runner(function, dimensions=4, iterations=5, population_size=12, seed=999)
    right = runner(function, dimensions=4, iterations=5, population_size=12, seed=999)

    assert [stats.best for stats in left] == [stats.best for stats in right]
    assert [stats.best_vector for stats in left] == [stats.best_vector for stats in right]

