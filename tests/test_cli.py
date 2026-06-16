from __future__ import annotations

from pathlib import Path

from evolution.cli import main


def test_cli_run_creates_csv_and_html(tmp_path: Path) -> None:
    output = tmp_path / "results"
    main(
        [
            "run",
            "--function",
            "rastrigin",
            "--dimensions",
            "3",
            "--iterations",
            "3",
            "--population",
            "10",
            "--repeats",
            "1",
            "--seed",
            "123",
            "--output",
            str(output),
        ]
    )

    assert (output / "summary.csv").exists()
    assert (output / "raw" / "rastrigin_3d_ae_seed123.csv").exists()
    assert (output / "raw" / "rastrigin_3d_de_seed10123.csv").exists()
    assert (output / "plots" / "rastrigin_3d_convergence.html").exists()


def test_cli_simulate_creates_plotly_html(tmp_path: Path) -> None:
    output = tmp_path / "animation.html"
    main(
        [
            "simulate",
            "--algorithm",
            "de",
            "--function",
            "rastrigin",
            "--iterations",
            "3",
            "--population",
            "10",
            "--seed",
            "123",
            "--output",
            str(output),
        ]
    )

    assert output.exists()
    html = output.read_text(encoding="utf-8")
    assert "Plotly" in html
    assert "function surface" in html
    assert "population" in html


def test_cli_simulate_all_creates_animation_set(tmp_path: Path) -> None:
    output = tmp_path / "animations"
    main(
        [
            "simulate",
            "--algorithm",
            "all",
            "--function",
            "all",
            "--iterations",
            "1",
            "--population",
            "4",
            "--seed",
            "123",
            "--output",
            str(output),
            "--surface-resolution",
            "5",
        ]
    )

    assert len(list(output.glob("*_3d_seed123.html"))) == 10
    assert (output / "rastrigin_ae_3d_seed123.html").exists()
    assert (output / "rastrigin_de_3d_seed123.html").exists()
