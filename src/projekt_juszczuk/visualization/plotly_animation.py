from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go

from projekt_juszczuk.functions.base import BenchmarkFunction
from projekt_juszczuk.individual import IterationStats


def _frame_title(algorithm: str, function_name: str, stats: IterationStats) -> str:
    return (
        f"{algorithm.upper()} - {function_name} - iteration {stats.iteration} "
        f"| best={stats.best:.6g}, avg={stats.average:.6g}, worst={stats.worst:.6g}"
    )


def write_3d_animation(
    path: Path,
    history: list[IterationStats],
    algorithm: str,
    function: BenchmarkFunction,
    surface_resolution: int = 55,
) -> None:
    if not history:
        raise ValueError("History cannot be empty.")
    if surface_resolution < 5:
        raise ValueError("Surface resolution must be at least 5.")

    path.parent.mkdir(parents=True, exist_ok=True)
    first = history[0]
    fixed_x3 = min(max(0.0, function.lower_bound), function.upper_bound)

    x_values = _linspace(function.lower_bound, function.upper_bound, surface_resolution)
    y_values = _linspace(function.lower_bound, function.upper_bound, surface_resolution)
    surface_z = [
        [function.evaluate([x_value, y_value, fixed_x3]) for x_value in x_values]
        for y_value in y_values
    ]

    surface = go.Surface(
        x=x_values,
        y=y_values,
        z=surface_z,
        colorscale="Turbo",
        opacity=0.74,
        showscale=True,
        colorbar={"title": "surface f(x1,x2)"},
        name="function surface",
        hovertemplate="x1=%{x:.4g}<br>x2=%{y:.4g}<br>f=%{z:.6g}<extra></extra>",
    )

    def scatter_for(stats: IterationStats) -> go.Scatter3d:
        projected_fitness = [
            function.evaluate([individual[0], individual[1], fixed_x3])
            for individual in stats.population
        ]
        return go.Scatter3d(
            x=[individual[0] for individual in stats.population],
            y=[individual[1] for individual in stats.population],
            z=projected_fitness,
            mode="markers",
            marker={
                "size": 7,
                "color": "#ff0000",
                "opacity": 1.0,
                "line": {"color": "black", "width": 1},
            },
            name="population",
            text=[
                (
                    f"x1={individual[0]:.6g}<br>x2={individual[1]:.6g}<br>x3={individual[2]:.6g}"
                    f"<br>actual fitness={fitness:.6g}<br>surface fitness={projected:.6g}"
                )
                for individual, fitness, projected in zip(stats.population, stats.fitness_values, projected_fitness)
            ],
            hovertemplate="%{text}<extra></extra>",
        )

    frames = [
        go.Frame(
            data=[scatter_for(stats)],
            traces=[1],
            name=str(stats.iteration),
            layout=go.Layout(title=_frame_title(algorithm, function.name, stats)),
        )
        for stats in history
    ]

    slider_steps = [
        {
            "args": [
                [str(stats.iteration)],
                {"frame": {"duration": 0, "redraw": True}, "mode": "immediate"},
            ],
            "label": str(stats.iteration),
            "method": "animate",
        }
        for stats in history
    ]

    figure = go.Figure(data=[surface, scatter_for(first)], frames=frames)
    figure.update_layout(
        title=_frame_title(algorithm, function.name, first),
        scene={
            "xaxis": {"title": "x1", "range": [function.lower_bound, function.upper_bound]},
            "yaxis": {"title": "x2", "range": [function.lower_bound, function.upper_bound]},
            "zaxis": {"title": f"f(x1, x2, x3={fixed_x3:.4g})"},
            "camera": {"eye": {"x": 1.6, "y": 1.6, "z": 0.9}},
        },
        legend={"orientation": "h"},
        updatemenus=[
            {
                "type": "buttons",
                "buttons": [
                    {
                        "label": "Play",
                        "method": "animate",
                        "args": [
                            None,
                            {
                                "frame": {"duration": 300, "redraw": True},
                                "fromcurrent": True,
                            },
                        ],
                    },
                    {
                        "label": "Pause",
                        "method": "animate",
                        "args": [
                            [None],
                            {
                                "frame": {"duration": 0, "redraw": True},
                                "mode": "immediate",
                            },
                        ],
                    },
                ],
            }
        ],
        sliders=[{"active": 0, "steps": slider_steps, "currentvalue": {"prefix": "Iteration: "}}],
    )
    figure.write_html(path, include_plotlyjs=True, full_html=True)


def _linspace(start: float, stop: float, count: int) -> list[float]:
    if count == 1:
        return [start]
    step = (stop - start) / (count - 1)
    return [start + index * step for index in range(count)]
