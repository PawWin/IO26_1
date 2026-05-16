from __future__ import annotations

from pathlib import Path

import plotly.graph_objects as go

from projekt_juszczuk.individual import IterationStats


def write_convergence_plot(
    path: Path,
    function_name: str,
    dimensions: int,
    ae_history: list[IterationStats],
    de_history: list[IterationStats],
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=[stats.iteration for stats in ae_history],
            y=[stats.best for stats in ae_history],
            mode="lines",
            name="AE best",
        )
    )
    figure.add_trace(
        go.Scatter(
            x=[stats.iteration for stats in de_history],
            y=[stats.best for stats in de_history],
            mode="lines",
            name="DE best",
        )
    )
    figure.update_layout(
        title=f"Convergence - {function_name} ({dimensions}D)",
        xaxis_title="Iteration",
        yaxis_title="Best fitness",
    )
    figure.write_html(path, include_plotlyjs=True, full_html=True)

