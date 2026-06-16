from __future__ import annotations

from .base import BenchmarkFunction
from .michalewicz import FUNCTION as MICHALEWICZ
from .rastrigin import FUNCTION as RASTRIGIN
from .rosenbrock import FUNCTION as ROSENBROCK
from .rotated_hyper_ellipsoid import FUNCTION as ROTATED_HYPER_ELLIPSOID
from .zakharov import FUNCTION as ZAKHAROV


FUNCTIONS: dict[str, BenchmarkFunction] = {
    ROTATED_HYPER_ELLIPSOID.name: ROTATED_HYPER_ELLIPSOID,
    ZAKHAROV.name: ZAKHAROV,
    MICHALEWICZ.name: MICHALEWICZ,
    RASTRIGIN.name: RASTRIGIN,
    ROSENBROCK.name: ROSENBROCK,
}


def get_function(name: str) -> BenchmarkFunction:
    try:
        return FUNCTIONS[name]
    except KeyError as exc:
        valid = ", ".join(sorted(FUNCTIONS))
        raise ValueError(f"Unknown function {name!r}. Valid choices: {valid}.") from exc

