from __future__ import annotations

from dataclasses import dataclass
from html import escape
from pathlib import Path

import plotly.graph_objects as go
from plotly.subplots import make_subplots

from evolution.functions.base import BenchmarkFunction
from evolution.individual import IterationStats


@dataclass(frozen=True)
class SimulationReportEntry:
    algorithm: str
    function: BenchmarkFunction
    history: list[IterationStats]
    surface_resolution: int
    fitness_history: list[IterationStats] | None = None
    fitness_dimensions: int = 2
    animation_dimensions: int = 3


def _frame_title(algorithm: str, function_name: str, stats: IterationStats) -> str:
    return (
        f"{algorithm.upper()} - {function_name} - pokolenie {stats.iteration} "
        f"| najlepsza={stats.best:.6g}, średnia={stats.average:.6g}, najgorsza={stats.worst:.6g}"
    )


def build_3d_animation_figure(
    history: list[IterationStats],
    algorithm: str,
    function: BenchmarkFunction,
    surface_resolution: int = 55,
) -> go.Figure:
    if not history:
        raise ValueError("History cannot be empty.")
    if surface_resolution < 5:
        raise ValueError("Surface resolution must be at least 5.")

    first = history[0]
    fixed_x3 = min(max(0.0, function.lower_bound), function.upper_bound)
    surface_lower_bound = (
        function.lower_bound if function.surface_lower_bound is None else function.surface_lower_bound
    )
    surface_upper_bound = (
        function.upper_bound if function.surface_upper_bound is None else function.surface_upper_bound
    )
    surface_y_lower_bound = (
        surface_lower_bound if function.surface_y_lower_bound is None else function.surface_y_lower_bound
    )
    surface_y_upper_bound = (
        surface_upper_bound if function.surface_y_upper_bound is None else function.surface_y_upper_bound
    )

    def surface_value(x1: float, x2: float) -> float:
        if function.surface_evaluate is not None:
            return function.surface_evaluate(x1, x2)
        return function.evaluate([x1, x2, fixed_x3])

    x_values = _linspace(surface_lower_bound, surface_upper_bound, surface_resolution)
    y_values = _linspace(surface_y_lower_bound, surface_y_upper_bound, surface_resolution)
    surface_z = [
        [surface_value(x_value, y_value) for x_value in x_values]
        for y_value in y_values
    ]
    zaxis_title = (
        "f(x1, x2)"
        if function.surface_evaluate is not None
        else f"f(x1, x2, x3={fixed_x3:.4g})"
    )

    surface = go.Surface(
        x=x_values,
        y=y_values,
        z=surface_z,
        colorscale="Turbo",
        opacity=0.74,
        showscale=True,
        colorbar={"title": "powierzchnia f(x1,x2)"},
        name="powierzchnia funkcji",
        hovertemplate="x1=%{x:.4g}<br>x2=%{y:.4g}<br>f=%{z:.6g}<extra></extra>",
    )

    def scatter_for(stats: IterationStats) -> go.Scatter3d:
        projected_fitness = [
            surface_value(individual[0], individual[1])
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
            name="populacja",
            text=[
                (
                    f"x1={individual[0]:.6g}<br>x2={individual[1]:.6g}<br>x3={individual[2]:.6g}"
                    f"<br>wartość rzeczywista={fitness:.6g}<br>wartość na powierzchni={projected:.6g}"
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
            "xaxis": {"title": "x1", "range": [surface_lower_bound, surface_upper_bound]},
            "yaxis": {"title": "x2", "range": [surface_y_lower_bound, surface_y_upper_bound]},
            "zaxis": {"title": zaxis_title},
            "camera": {"eye": {"x": 1.6, "y": 1.6, "z": 0.9}},
        },
        legend={"orientation": "h"},
        updatemenus=[
            {
                "type": "buttons",
                "buttons": [
                    {
                        "label": "Odtwórz",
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
                        "label": "Pauza",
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
        sliders=[{"active": 0, "steps": slider_steps, "currentvalue": {"prefix": "Pokolenie: "}}],
    )
    return figure


def build_fitness_comparison_figure(entries: list[SimulationReportEntry]) -> go.Figure:
    if not entries:
        raise ValueError("Fitness comparison cannot be empty.")
    if any(not (entry.fitness_history or entry.history) for entry in entries):
        raise ValueError("History cannot be empty.")

    metrics = [
        ("Najlepsza wartość", "best"),
        ("Średnia wartość", "average"),
        ("Najgorsza wartość", "worst"),
    ]
    colors = {
        "ae": "#0f766e",
        "de": "#b42318",
    }
    figure = make_subplots(
        rows=len(metrics),
        cols=1,
        shared_xaxes=True,
        subplot_titles=[metric_name for metric_name, _ in metrics],
        vertical_spacing=0.08,
    )
    for row, (metric_name, metric_attribute) in enumerate(metrics, start=1):
        for entry in entries:
            algorithm = entry.algorithm.lower()
            history = entry.fitness_history or entry.history
            figure.add_trace(
                go.Scatter(
                    x=[stats.iteration for stats in history],
                    y=[getattr(stats, metric_attribute) for stats in history],
                    mode="lines",
                    name=entry.algorithm.upper(),
                    legendgroup=algorithm,
                    showlegend=row == 1,
                    line={"color": colors.get(algorithm, "#374151"), "width": 2.5},
                ),
                row=row,
                col=1,
            )
        figure.update_yaxes(title_text=metric_name, row=row, col=1)

    function_name = entries[0].function.name
    figure.update_layout(
        title=f"{function_name} - historia wartości funkcji celu ({entries[0].fitness_dimensions}D)",
        height=680,
        margin={"l": 72, "r": 28, "t": 76, "b": 54},
        paper_bgcolor="#ffffff",
        plot_bgcolor="#fbfaf5",
        legend={"orientation": "h", "x": 0, "y": 1.08},
    )
    figure.update_xaxes(title_text="Pokolenie", row=len(metrics), col=1)
    return figure


def write_3d_animation(
    path: Path,
    history: list[IterationStats],
    algorithm: str,
    function: BenchmarkFunction,
    surface_resolution: int = 55,
) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    figure = build_3d_animation_figure(history, algorithm, function, surface_resolution)
    figure.write_html(path, include_plotlyjs=True, full_html=True)


def write_3d_animation_report(
    path: Path,
    history: list[IterationStats],
    algorithm: str,
    function: BenchmarkFunction,
    surface_resolution: int = 55,
    fitness_history: list[IterationStats] | None = None,
    fitness_dimensions: int = 2,
) -> None:
    write_simulation_report(
        path,
        [
            SimulationReportEntry(
                algorithm=algorithm,
                function=function,
                history=history,
                surface_resolution=surface_resolution,
                fitness_history=fitness_history,
                fitness_dimensions=fitness_dimensions,
            )
        ],
    )


def write_simulation_report(path: Path, entries: list[SimulationReportEntry]) -> None:
    if not entries:
        raise ValueError("Simulation report cannot be empty.")

    path.parent.mkdir(parents=True, exist_ok=True)
    sections: list[str] = []
    entries_by_function: dict[str, list[SimulationReportEntry]] = {}
    for entry in entries:
        entries_by_function.setdefault(entry.function.name, []).append(entry)

    graph_index = 0
    for function_name, function_entries in entries_by_function.items():
        fitness_figure = build_fitness_comparison_figure(function_entries)
        include_plotlyjs: bool | str = True if graph_index == 0 else False
        fitness_html = fitness_figure.to_html(
            include_plotlyjs=include_plotlyjs,
            full_html=False,
            config={"responsive": True, "displaylogo": False},
        )
        graph_index += 1

        animation_blocks: list[str] = []
        for entry in function_entries:
            first = entry.history[0]
            final = entry.history[-1]
            animation_figure = build_3d_animation_figure(
                entry.history,
                entry.algorithm,
                entry.function,
                entry.surface_resolution,
            )
            animation_html = animation_figure.to_html(
                include_plotlyjs=False,
                full_html=False,
                config={"responsive": True, "displaylogo": False},
            )
            animation_blocks.append(
            f"""
      <article class="animation-panel">
        <div class="animation-heading">
          <div>
            <p class="eyebrow">Symulacja {escape(entry.algorithm.upper())}</p>
            <h3>Ruch populacji 3D</h3>
          </div>
          <div class="score-strip" aria-label="Statystyki końcowego pokolenia algorytmu {escape(entry.algorithm.upper())}">
            <span><strong>{final.best:.6g}</strong> najlepsza</span>
            <span><strong>{final.average:.6g}</strong> średnia</span>
            <span><strong>{final.worst:.6g}</strong> najgorsza</span>
          </div>
        </div>
        <div class="meta-grid">
          <div><span>Iteracje</span><strong>{len(entry.history) - 1}</strong></div>
          <div><span>Populacja</span><strong>{len(final.population)}</strong></div>
          <div><span>Start</span><strong>{first.best:.6g}</strong></div>
          <div><span>Koniec</span><strong>{final.best:.6g}</strong></div>
        </div>
        <div class="plot-shell">
          {animation_html}
        </div>
      </article>
"""
            )

        algorithms_for_function = ", ".join(entry.algorithm.upper() for entry in function_entries)
        population_sizes = ", ".join(
            str(len((entry.fitness_history or entry.history)[-1].population))
            for entry in function_entries
        )
        iteration_counts = ", ".join(
            str(len(entry.fitness_history or entry.history) - 1)
            for entry in function_entries
        )
        dimensions_label = (
            f"wykresy {function_entries[0].fitness_dimensions}D / "
            f"animacja {function_entries[0].animation_dimensions}D"
        )
        animations_html = "\n".join(animation_blocks)
        sections.append(
            f"""
    <section class="simulation-block">
      <div class="section-heading">
        <div>
          <p class="eyebrow">Symulacja funkcji</p>
          <h2>{escape(function_name)}</h2>
        </div>
      </div>
      <div class="meta-grid">
        <div><span>Algorytmy</span><strong>{escape(algorithms_for_function)}</strong></div>
        <div><span>Pokolenia</span><strong>{escape(iteration_counts)}</strong></div>
        <div><span>Populacja</span><strong>{escape(population_sizes)}</strong></div>
        <div><span>Wymiary</span><strong>{escape(dimensions_label)}</strong></div>
      </div>
      <h3>Metryki funkcji celu</h3>
      <div class="fitness-shell">
        {fitness_html}
      </div>
{animations_html}
    </section>
"""
        )

    function_names = ", ".join(dict.fromkeys(entry.function.name for entry in entries))
    algorithms = ", ".join(dict.fromkeys(entry.algorithm.upper() for entry in entries))
    dimensions_summary = (
        f"wykresy {entries[0].fitness_dimensions}D / "
        f"animacja {entries[0].animation_dimensions}D"
    )
    body = "\n".join(sections)
    path.write_text(
        f"""<!doctype html>
<html lang="pl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Raport symulacji AE/DE</title>
  <style>
    :root {{
      color-scheme: light;
      --ink: #17211d;
      --muted: #5f6b65;
      --paper: #f4f2ec;
      --panel: #fffdf7;
      --line: #d9d2c3;
      --accent: #0f766e;
      --accent-2: #b42318;
      --shadow: 0 24px 70px rgba(39, 32, 20, 0.14);
    }}
    * {{
      box-sizing: border-box;
    }}
    body {{
      margin: 0;
      color: var(--ink);
      background:
        linear-gradient(90deg, rgba(23, 33, 29, 0.045) 1px, transparent 1px),
        linear-gradient(rgba(23, 33, 29, 0.035) 1px, transparent 1px),
        var(--paper);
      background-size: 42px 42px;
      font-family: Georgia, "Times New Roman", serif;
    }}
    header {{
      max-width: 1240px;
      margin: 0 auto;
      padding: 44px 24px 28px;
    }}
    .kicker {{
      margin: 0 0 14px;
      color: var(--accent);
      font: 700 12px/1.2 Verdana, sans-serif;
      letter-spacing: 0.12em;
      text-transform: uppercase;
    }}
    h1 {{
      max-width: 980px;
      margin: 0;
      font-size: clamp(38px, 6vw, 86px);
      line-height: 0.95;
      letter-spacing: 0;
    }}
    .intro {{
      margin-top: 24px;
      border-top: 2px solid var(--ink);
      padding-top: 18px;
    }}
    .intro p {{
      max-width: 780px;
      margin: 0;
      color: var(--muted);
      font-size: 18px;
      line-height: 1.55;
    }}
    .summary {{
      display: grid;
      grid-template-columns: repeat(3, minmax(0, 1fr));
      gap: 10px;
      margin-top: 22px;
      min-width: 0;
      font-family: Verdana, sans-serif;
    }}
    .summary div,
    .meta-grid div {{
      border: 1px solid var(--line);
      background: rgba(255, 253, 247, 0.82);
      padding: 12px;
    }}
    .summary span,
    .meta-grid span {{
      display: block;
      color: var(--muted);
      font-size: 11px;
      text-transform: uppercase;
    }}
    .summary strong,
    .meta-grid strong {{
      display: block;
      margin-top: 6px;
      font-size: 18px;
      color: var(--ink);
      overflow-wrap: anywhere;
    }}
    main {{
      max-width: 1240px;
      margin: 0 auto;
      padding: 8px 24px 48px;
    }}
    .simulation-block {{
      margin: 28px 0 44px;
      padding: 22px;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: rgba(255, 253, 247, 0.94);
      box-shadow: var(--shadow);
    }}
    .section-heading {{
      display: flex;
      justify-content: space-between;
      gap: 20px;
      align-items: start;
      margin-bottom: 16px;
    }}
    .eyebrow {{
      margin: 0 0 6px;
      color: var(--accent-2);
      font: 700 12px/1.2 Verdana, sans-serif;
      letter-spacing: 0.1em;
      text-transform: uppercase;
    }}
    h2 {{
      margin: 0;
      font-size: clamp(26px, 4vw, 46px);
      line-height: 1;
      text-transform: capitalize;
    }}
    .score-strip {{
      display: flex;
      flex-wrap: wrap;
      justify-content: flex-end;
      gap: 8px;
      font-family: Verdana, sans-serif;
    }}
    .score-strip span {{
      border: 1px solid var(--line);
      background: #f8f3e7;
      padding: 9px 11px;
      color: var(--muted);
      font-size: 12px;
    }}
    .score-strip strong {{
      color: var(--ink);
    }}
    .meta-grid {{
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 10px;
      margin-bottom: 16px;
      font-family: Verdana, sans-serif;
    }}
    .animation-panel {{
      margin-top: 22px;
    }}
    .animation-heading {{
      display: flex;
      justify-content: space-between;
      gap: 20px;
      align-items: start;
      margin-bottom: 12px;
    }}
    .animation-heading h3 {{
      margin-top: 0;
    }}
    .plot-shell {{
      min-height: 720px;
      border: 1px solid var(--line);
      background: #ffffff;
      overflow: hidden;
    }}
    .fitness-shell {{
      min-height: 680px;
      margin-bottom: 18px;
      border: 1px solid var(--line);
      background: #ffffff;
      overflow: hidden;
    }}
    h3 {{
      margin: 22px 0 10px;
      font-size: 20px;
      line-height: 1.15;
    }}
    .fitness-shell .plotly-graph-div {{
      min-height: 680px;
    }}
    .plot-shell .plotly-graph-div {{
      min-height: 720px;
    }}
    @media (max-width: 760px) {{
      header {{
        padding-top: 30px;
      }}
      .section-heading,
      .animation-heading {{
        display: block;
      }}
      .summary,
      .meta-grid {{
        grid-template-columns: 1fr 1fr;
      }}
      .summary {{
        margin-top: 16px;
      }}
      .score-strip {{
        justify-content: flex-start;
        margin-top: 14px;
      }}
      .simulation-block {{
        padding: 14px;
      }}
      .plot-shell,
      .plot-shell .plotly-graph-div {{
        min-height: 620px;
      }}
      .fitness-shell,
      .fitness-shell .plotly-graph-div {{
        min-height: 620px;
      }}
    }}
  </style>
</head>
<body>
  <header>
    <p class="kicker">Raport symulacji 3D</p>
    <h1>Ruch populacji na powierzchni funkcji celu</h1>
    <div class="intro">
      <p>
        Raport pokazuje animowany przebieg populacji w trzech wymiarach. Powierzchnia przedstawia przekrój funkcji
        po osiach x1 i x2, a punkty pokazują osobniki populacji w kolejnych pokoleniach.
      </p>
      <div class="summary" aria-label="Podsumowanie raportu">
        <div><span>Funkcje</span><strong>{escape(function_names)}</strong></div>
        <div><span>Algorytmy</span><strong>{escape(algorithms)}</strong></div>
        <div><span>Wymiary</span><strong>{escape(dimensions_summary)}</strong></div>
      </div>
    </div>
  </header>
  <main>
{body}
  </main>
</body>
</html>
""",
        encoding="utf-8",
    )


def _linspace(start: float, stop: float, count: int) -> list[float]:
    if count == 1:
        return [start]
    step = (stop - start) / (count - 1)
    return [start + index * step for index in range(count)]
