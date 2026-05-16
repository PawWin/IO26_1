from __future__ import annotations

import math

import pytest

from projekt_juszczuk.functions import FUNCTIONS


@pytest.mark.parametrize("dimensions", [3, 10, 49])
def test_all_functions_accept_valid_dimensions(dimensions: int) -> None:
    vector = [0.1] * dimensions
    for function in FUNCTIONS.values():
        value = function.evaluate(vector)
        assert isinstance(value, float)
        assert math.isfinite(value)


@pytest.mark.parametrize("dimensions", [0, 1, 2, 50])
def test_all_functions_reject_invalid_dimensions(dimensions: int) -> None:
    vector = [0.1] * dimensions
    for function in FUNCTIONS.values():
        with pytest.raises(ValueError):
            function.evaluate(vector)


def test_known_minima() -> None:
    assert FUNCTIONS["rastrigin"].evaluate([0.0, 0.0, 0.0]) == pytest.approx(0.0)
    assert FUNCTIONS["zakharov"].evaluate([0.0, 0.0, 0.0]) == pytest.approx(0.0)
    assert FUNCTIONS["rotated_hyper_ellipsoid"].evaluate([0.0, 0.0, 0.0]) == pytest.approx(0.0)
    assert FUNCTIONS["rosenbrock"].evaluate([1.0, 1.0, 1.0]) == pytest.approx(0.0)

