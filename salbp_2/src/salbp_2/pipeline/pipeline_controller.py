# ---------------------------------------------------------------------------
# KI-GENERIERT: Datei überarbeitet von Claude Opus 5.5 (Anthropic) am
# 14.12.2026 auf Anweisung des Autors (Kommandozeile, Konfigurationsdatei,
# Auswertung, Export, Protokollierung). Ablauf Parser -> Runner nach Entwurf des Autors.
# KI: K18. Siehe docs/KI_Nutzung.md.
# Grund: Die geplante Bearbeitungszeit für die Implementierung war abgelaufen.
# Ab diesem Stand (14.12.2026) wurde der verbleibende Quelltext KI-generiert.
# ---------------------------------------------------------------------------
"""Steuert einen kompletten Lauf: Einlesen -> Experiment -> Auswertung -> Export.

Aufruf (im Ordner salbp_2):
    uv run salbp-2 --config experiment.toml
Einzelne Werte lassen sich auf der Kommandozeile überschreiben:
    uv run salbp-2 --config experiment.toml --seed 5
Ohne Datei geht es weiterhin nur mit der Kommandozeile:
    uv run salbp-2 --data <Ordner mit .alb-Dateien> --m 7 --seed 42
"""

import argparse
import shutil
from pathlib import Path

from salbp_2.data.parser import parse_folder
from salbp_2.evaluation.evaluation_job import per_instance, summary
from salbp_2.experiment.config_class import Configuration
from salbp_2.experiment.config_loader import ConfigError, build_settings
from salbp_2.experiment.experiment_runner import run_experiment
from salbp_2.export.export_job import export_all, make_run_dir
from salbp_2.export.logger_setup import setup_logging


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="SALBP-2: SA mit RPW- vs. Zufallsstart")
    p.add_argument("--config", type=Path, default=None,
                   help="Konfigurationsdatei (TOML), z. B. experiment.toml")
    # Standardwerte None: dann gilt der Wert aus der Datei bzw. der Standardwert
    p.add_argument("--data", type=Path, default=None,
                   help="Ordner mit den Instanzdateien (*.alb)")
    p.add_argument("--m", type=int, default=None, help="Anzahl Stationen")
    p.add_argument("--seed", type=int, default=None, help="Zufalls-Seed")
    p.add_argument("--time-budget", type=float, default=None,
                   help="Zeitbudget in Sekunden")
    p.add_argument("--out", type=Path, default=None,
                   help="Basisordner für die Ergebnisse")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    try:
        settings = build_settings(args.config, {
            "data": args.data, "m": args.m, "seed": args.seed,
            "time_budget": args.time_budget, "out": args.out,
        })
    except ConfigError as e:
        raise SystemExit(f"Fehler in den Einstellungen: {e}")

    config = Configuration(seed=settings.seed, m=settings.m,
                           time_budget=settings.time_budget)

    run_dir = make_run_dir(settings.out, config.m, config.seed)
    log = setup_logging(run_dir)
    log.info("Start: %s", config)
    log.info("Einstellungen: %s", settings.as_dict())
    log.info("Ergebnisordner: %s", run_dir)
    if args.config is not None:
        # Kopie der verwendeten Datei, damit der Lauf nachvollziehbar bleibt
        shutil.copy(args.config, run_dir / "experiment.toml")

    # 1. Einlesen
    instances = parse_folder(settings.data)
    if not instances:
        log.error("Keine Instanzen in %s gefunden.", settings.data)
        raise SystemExit(1)
    log.info("%d Instanzen eingelesen aus %s", len(instances), settings.data)

    # 2. Experiment
    experiment = run_experiment(instances, m=config.m, seed=config.seed,
                                time_budget=config.time_budget)
    for r in experiment["results"]:
        log.info("%s | %-9s | Start c=%s -> SA c=%s",
                 r["instance"], r["variant"], r["initial_solution_c"], r["c"])

    # 3. Auswertung
    rows = per_instance(experiment["results"])
    result = summary(rows)
    log.info("Zusammenfassung: %s", result)

    # 4. Export
    export_all(run_dir, rows, result, experiment)
    log.info("Export abgeschlossen: %s", run_dir)


if __name__ == "__main__":
    main()
