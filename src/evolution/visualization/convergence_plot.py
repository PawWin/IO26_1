from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go
from plotly.subplots import make_subplots

from evolution.individual import IterationStats


def _add_fitness_traces(
    figure: go.Figure,
    row: int,
    metric_name: str,
    metric_attribute: str,
    ae_history: list[IterationStats],
    de_history: list[IterationStats],
) -> None:
    figure.add_trace(
        go.Scatter(
            x=[stats.iteration for stats in ae_history],
            y=[getattr(stats, metric_attribute) for stats in ae_history],
            mode="lines",
            name=f"AE - {metric_name}",
            legendgroup=metric_name,
        ),
        row=row,
        col=1,
    )
    figure.add_trace(
        go.Scatter(
            x=[stats.iteration for stats in de_history],
            y=[getattr(stats, metric_attribute) for stats in de_history],
            mode="lines",
            name=f"DE - {metric_name}",
            legendgroup=metric_name,
        ),
        row=row,
        col=1,
    )


FITNESS_METRICS = [
    ("Najlepsza wartość", "best"),
    ("Średnia wartość", "average"),
    ("Najgorsza wartość", "worst"),
]


def write_convergence_plot(
    path: Path,
    function_name: str,
    dimensions: int,
    ae_history: list[IterationStats],
    de_history: list[IterationStats],
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    figure = make_subplots(
        rows=len(FITNESS_METRICS),
        cols=1,
        shared_xaxes=True,
        subplot_titles=[name for name, _ in FITNESS_METRICS],
        vertical_spacing=0.08,
    )
    for row, (metric_name, metric_attribute) in enumerate(FITNESS_METRICS, start=1):
        _add_fitness_traces(figure, row, metric_name, metric_attribute, ae_history, de_history)
        figure.update_yaxes(title_text=metric_name, row=row, col=1)

    figure.update_layout(
        title=f"Zbieżność - {function_name} ({dimensions}D)",
        height=900,
    )
    figure.update_xaxes(title_text="Pokolenie", row=len(FITNESS_METRICS), col=1)
    figure.write_html(path, include_plotlyjs=True, full_html=True)
