# ---------------------------------------------------------------------------
# KI-GENERIERT: vollständige Datei erstellt von Claude Opus 5.5 (Anthropic)
# am 14.12.2026 auf Anweisung des Autors. KI: K18. Siehe docs/KI_Nutzung.md.
# Grund: Die geplante Bearbeitungszeit für die Implementierung war abgelaufen.
# Ab diesem Stand (14.12.2026) wurde der verbleibende Quelltext KI-generiert.
# ---------------------------------------------------------------------------
"""Export-Komponente: schreibt die Ergebnisse eines Experiments in Dateien.

Rechnet nichts selbst. Die Kennzahlen kommen fertig aus evaluation_job.

Ausgabe in einem eigenen Ordner pro Lauf:
    per_instance.csv   Tabelle aus per_instance (eine Zeile pro Instanz)
    summary.json       Ergebnis von summary und die Konfiguration des Laufs
    raw_results.json   alle Rohergebnisse des Runners (für Nachvollziehbarkeit)
"""

import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from salbp_2.evaluation.evaluation_job import InstanceRow


def make_run_dir(base: Path, m: int, seed: int) -> Path:
    """Legt einen Ordner wie results/2026-12-14_10-30-00_m7_seed42 an."""
    stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    run_dir = base / f"{stamp}_m{m}_seed{seed}"
    run_dir.mkdir(parents=True, exist_ok=False)
    return run_dir


def save_csv(rows: list[InstanceRow], path: Path) -> None:
    """Speichert die Tabelle pro Instanz als CSV-Datei."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["instance", "c_rpw", "c_random"]
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def save_json(data: Any, path: Path) -> None:
    """Speichert beliebige JSON-fähige Daten (dict, list, Zahlen, Text)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def export_all(run_dir: Path, rows: list[InstanceRow],
               summary: dict[str, Any], experiment: dict[str, Any]) -> None:
    """Schreibt alle drei Dateien eines Laufs."""
    save_csv(rows, run_dir / "per_instance.csv")
    save_json({"config": experiment["config"], "summary": summary},
              run_dir / "summary.json")
    save_json(experiment["results"], run_dir / "raw_results.json")
