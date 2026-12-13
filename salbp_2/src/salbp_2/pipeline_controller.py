# ---------------------------------------------------------------------------
# KI-GENERIERT: Datei überarbeitet von Claude Opus 5.5 (Anthropic) am
# 14.12.2026 auf Anweisung des Autors (Kommandozeile, Auswertung, Export,
# Protokollierung). Ablauf Parser -> Runner nach Entwurf des Autors.
# Siehe docs/KI_Nutzung.md.
# Grund: Die geplante Bearbeitungszeit für die Implementierung war abgelaufen.
# Ab diesem Stand (14.12.2026) wurde der verbleibende Quelltext KI-generiert.
# ---------------------------------------------------------------------------
"""Steuert einen kompletten Lauf: Einlesen -> Experiment -> Auswertung -> Export.

Aufruf (im Ordner salbp_2/src/salbp_2):
    python pipeline_controller.py --data <Ordner mit .alb-Dateien> --m 7 --seed 42
"""

import argparse
from pathlib import Path

from config_class import Configuration
from evaluation_job import per_instance, summary
from experiment_runner import run_experiment
from export_job import export_all, make_run_dir
from logger_setup import setup_logging
from parser import parse_folder


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="SALBP-2: SA mit RPW- vs. Zufallsstart")
    p.add_argument("--data", type=Path, required=True,
                   help="Ordner mit den Instanzdateien (*.alb)")
    p.add_argument("--m", type=int, default=7, help="Anzahl Stationen")
    p.add_argument("--seed", type=int, default=42, help="Zufalls-Seed")
    p.add_argument("--time-budget", type=float, default=60,
                   help="Zeitbudget in Sekunden")
    p.add_argument("--out", type=Path, default=Path("results"),
                   help="Basisordner für die Ergebnisse")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    config = Configuration(seed=args.seed, m=args.m, time_budget=args.time_budget)

    run_dir = make_run_dir(args.out, config.m, config.seed)
    log = setup_logging(run_dir)
    log.info("Start: %s", config)
    log.info("Ergebnisordner: %s", run_dir)

    # 1. Einlesen
    instances = parse_folder(args.data)
    if not instances:
        log.error("Keine Instanzen in %s gefunden.", args.data)
        raise SystemExit(1)
    log.info("%d Instanzen eingelesen aus %s", len(instances), args.data)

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
