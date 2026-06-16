# Projekt Juszczuk: AE vs DE

Manual implementation of an evolutionary algorithm (AE) and differential evolution (DE) for n-dimensional benchmark functions. The program reports per-iteration statistics and exports interactive Plotly.js HTML visualizations.

## Setup

```bash
uv sync
```

## Run all experiments

```bash
uv run python main.py run --function all --dimensions 10
```

## Run one experiment

```bash
uv run python main.py run --function rastrigin --dimensions 10 --seed 123
```

The installed script also works:

```bash
uv run projekt-juszczuk run --function all --dimensions 10
```

## Generate a 3D Plotly.js animation

```bash
uv run python main.py simulate --algorithm de --function rastrigin --seed 123
```

The simulation always uses three dimensions. The generated HTML contains a Plotly.js surface plot of the function slice `f(x1, x2, fixed_x3)` and animated population points moving over that shape. Point color represents the actual full 3D fitness, and hover text shows `x1`, `x2`, `x3`, actual fitness, and projected surface fitness.

Generate animations for every function and both algorithms:

```bash
uv run python main.py simulate --algorithm all --function all --seed 123
```

For a denser or lighter surface grid:

```bash
uv run python main.py simulate --algorithm de --function rastrigin --surface-resolution 80
```

## Outputs

```text
results/
  raw/
    rastrigin_10d_ae_seed123.csv
    rastrigin_10d_de_seed10123.csv
  plots/
    rastrigin_10d_convergence.html
  animations/
    rastrigin_de_3d_seed123.html
  summary.csv
```

Raw CSV columns:

```text
iteration,best,average,worst,best_vector
```

Summary CSV columns:

```text
function,dimensions,algorithm,repeats,best_value,mean_final_value,worst_final_value,seed_start
```

## Functions

All functions are minimized and support dimensions `3 <= n < 50`.

- `rotated_hyper_ellipsoid`: cumulative squared coordinates.
- `zakharov`: squared norm plus second and fourth powers of a weighted coordinate sum.
- `michalewicz`: multimodal sine-based function using `m = 10`.
- `rastrigin`: multimodal quadratic/cosine benchmark.
- `rosenbrock`: curved valley benchmark with optimum at `[1, ..., 1]`.

`Cross-in-Tray` and `Six-Hump Camel` were not implemented because they are standard 2D functions and the assignment requires n-dimensional support for `n >= 3`. They were replaced by `Rastrigin` and `Rosenbrock`.

## Algorithms

AE uses tournament selection, arithmetic crossover, Gaussian mutation, clipping to bounds, and elitism.

DE uses the `DE/rand/1/bin` variant with `F = 0.8` and `CR = 0.9`.

No ready-made evolutionary, differential evolution, `numpy`, or `scipy` implementations are used. Plotly is used only to export visualization HTML.
