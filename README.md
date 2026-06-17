# Algorytmy ewolucyjne: AE vs DE

Implementacja algorytmu ewolucyjnego (AE) oraz ewolucji różnicowej (DE) dla n-wymiarowych funkcji testowych. Program raportuje statystyki dla każdej iteracji i eksportuje interaktywne wizualizacje HTML w Plotly.js.
Wykres zbieżności zawiera osobne panele dla best fitness, mean fitness oraz worst fitness.

## Konfiguracja

```bash
uv sync
```

## Uruchomienie wszystkich eksperymentów

```bash
uv run python main.py run --function all --dimensions 2
```

## Uruchomienie jednego eksperymentu

```bash
uv run python main.py run --function rastrigin --dimensions 2 --seed 123
```

## Generowanie animacji 3D w Plotly.js

```bash
uv run python main.py simulate --algorithm de --function rastrigin --seed 123
```

Symulacja zawsze używa trzech wymiarów. Wygenerowany plik HTML zawiera wykres powierzchniowy Plotly.js dla przekroju funkcji `f(x1, x2, fixed_x3)` oraz animowane punkty populacji poruszające się po tej powierzchni.

Wygenerowanie animacji dla każdej funkcji i obu algorytmów:

```bash
uv run python main.py simulate --algorithm all --function all --seed 123
```

## Wyniki

```text
results/
  raw/
    rastrigin_10d_ae_seed123.csv
    rastrigin_10d_de_seed10123.csv
  plots/
    rastrigin_10d_convergence.html
  animations/
    rastrigin_de_3d_seed123.html
    simulation_report.html
  summary.csv
```

Kolumny surowego pliku CSV:

```text
iteration,best,average,worst,best_vector
```

Kolumny podsumowującego pliku CSV:

```text
function,dimensions,algorithm,repeats,best_value,mean_final_value,worst_final_value,seed_start
```

## Funkcje

Wszystkie funkcje są minimalizowane i obsługują wymiary `2 <= n < 50`.

- `rotated_hyper_ellipsoid`: skumulowane kwadraty współrzędnych.
- `zakharov`: norma kwadratowa oraz druga i czwarta potęga ważonej sumy współrzędnych.
- `michalewicz`: multimodalna funkcja oparta na sinusie, używająca `m = 10`.
- `rastrigin`: multimodalna funkcja kwadratowo-kosinusowa.
- `rosenbrock`: funkcja z zakrzywioną doliną i optimum w `[1, ..., 1]`.

## Algorytmy

AE używa selekcji turniejowej, krzyżowania arytmetycznego, mutacji Gaussowskiej, przycinania do ograniczeń oraz selekcji elitarnej typu `(mu + lambda)`: po ocenie dzieci najlepsze osobniki z połączonej populacji rodziców i dzieci przechodzą do kolejnego pokolenia.

DE używa wariantu `DE/rand/1/bin` z `F = 0.8` oraz `CR = 0.9`.

