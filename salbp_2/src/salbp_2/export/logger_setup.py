# ---------------------------------------------------------------------------
# KI-GENERIERT: vollständige Datei erstellt von Claude Opus 5.5 (Anthropic)
# am 14.12.2026 auf Anweisung des Autors. KI: K18. Siehe docs/KI_Nutzung.md.
# Grund: Die geplante Bearbeitungszeit für die Implementierung war abgelaufen.
# Ab diesem Stand (14.12.2026) wurde der verbleibende Quelltext KI-generiert.
# ---------------------------------------------------------------------------
"""Protokollierung eines Laufs mit dem Standardmodul logging.

Jede Meldung geht gleichzeitig auf die Konsole und in die Datei run.log im
Ordner des Laufs. So ist später nachvollziehbar, in welcher Reihenfolge was
passiert ist und mit welcher Konfiguration gerechnet wurde.
"""

import logging
from pathlib import Path

FORMAT = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"


def setup_logging(run_dir: Path, level: int = logging.INFO) -> logging.Logger:
    """Richtet Konsole und Datei run_dir/run.log ein und gibt den Logger zurück."""
    logger = logging.getLogger("salbp2")
    logger.setLevel(level)
    logger.handlers.clear()  # bei mehrfachem Aufruf keine doppelten Zeilen

    formatter = logging.Formatter(FORMAT, datefmt="%Y-%m-%d %H:%M:%S")

    console = logging.StreamHandler()
    console.setFormatter(formatter)
    logger.addHandler(console)

    file = logging.FileHandler(run_dir / "run.log", encoding="utf-8")
    file.setFormatter(formatter)
    logger.addHandler(file)

    return logger
