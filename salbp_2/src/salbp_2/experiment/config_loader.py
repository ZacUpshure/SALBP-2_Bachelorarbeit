# ---------------------------------------------------------------------------
# KI-GENERIERT: vollständige Datei erstellt von Claude Opus 5.5 (Anthropic)
# am 14.12.2026 auf Anweisung des Autors. KI: K18. Siehe docs/KI_Nutzung.md.
# Grund: Die geplante Bearbeitungszeit für die Implementierung war abgelaufen.
# Ab diesem Stand (14.12.2026) wurde der verbleibende Quelltext KI-generiert.
# ---------------------------------------------------------------------------
"""Einlesen der Versuchseinstellungen aus einer TOML-Datei.

Reihenfolge, wenn ein Wert mehrfach angegeben ist:
    Kommandozeile  >  Konfigurationsdatei  >  Standardwert

Relative Pfade in der Datei gelten relativ zum Ordner der Datei, damit das
Experiment unabhängig vom aktuellen Arbeitsverzeichnis gleich läuft.
"""

import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

DEFAULTS: dict[str, Any] = {
    "m": 7,
    "seed": 42,
    "time_budget": 60.0,
    "out": "results",
}
ALLOWED = {"data", "m", "seed", "time_budget", "out"}


class ConfigError(ValueError):
    """Ungültige oder unvollständige Versuchseinstellungen."""


@dataclass(frozen=True)
class ExperimentSettings:
    data: Path          # Ordner mit den Instanzdateien (*.alb)
    m: int              # Anzahl Stationen
    seed: int           # Zufalls-Seed
    time_budget: float  # Zeitbudget in Sekunden
    out: Path           # Basisordner für die Ergebnisse

    def as_dict(self) -> dict[str, Any]:
        """Für den Export als JSON (Pfade als Text)."""
        return {"data": str(self.data), "m": self.m, "seed": self.seed,
                "time_budget": self.time_budget, "out": str(self.out)}


def read_toml(path: Path) -> dict[str, Any]:
    """Liest die Datei und prüft auf unbekannte Schlüssel (z. B. Tippfehler)."""
    if not path.is_file():
        raise ConfigError(f"Konfigurationsdatei nicht gefunden: {path}")
    with open(path, "rb") as f:
        values = tomllib.load(f)
    unknown = set(values) - ALLOWED
    if unknown:
        raise ConfigError(f"Unbekannte Einstellungen in {path.name}: "
                          f"{', '.join(sorted(unknown))}. Erlaubt: {', '.join(sorted(ALLOWED))}")
    return values


def resolve(path_value: str | Path, base: Path) -> Path:
    p = Path(path_value).expanduser()
    return p if p.is_absolute() else (base / p).resolve()


def build_settings(config_path: Path | None,
                   cli: dict[str, Any]) -> ExperimentSettings:
    """Fügt Standardwerte, Datei und Kommandozeile zusammen und prüft das Ergebnis.

    cli enthält nur die Werte, die auf der Kommandozeile wirklich angegeben
    wurden (nicht angegebene sind None und werden ignoriert).
    """
    values: dict[str, Any] = dict(DEFAULTS)
    base = Path.cwd()
    if config_path is not None:
        file_values = read_toml(config_path)
        base = config_path.resolve().parent
        # Pfade aus der Datei relativ zur Datei auflösen
        for key in ("data", "out"):
            if key in file_values:
                file_values[key] = resolve(file_values[key], base)
        values.update(file_values)
    # Standard-Ergebnisordner liegt neben der Konfigurationsdatei
    values["out"] = resolve(values["out"], base)
    # Kommandozeile zuletzt; relative Pfade von dort gelten ab Arbeitsverzeichnis
    values.update({k: v for k, v in cli.items() if v is not None})

    if "data" not in values:
        raise ConfigError("Kein Datenordner angegeben (Einstellung 'data' "
                          "in der Datei oder --data auf der Kommandozeile).")

    try:
        settings = ExperimentSettings(
            data=resolve(values["data"], Path.cwd()),
            m=int(values["m"]),
            seed=int(values["seed"]),
            time_budget=float(values["time_budget"]),
            out=resolve(values["out"], Path.cwd()),
        )
    except (TypeError, ValueError) as e:
        raise ConfigError(f"Ungültiger Wert in den Einstellungen: {e}") from e

    if not settings.data.is_dir():
        raise ConfigError(f"Datenordner existiert nicht: {settings.data}")
    if settings.m < 1:
        raise ConfigError(f"m muss mindestens 1 sein, ist {settings.m}")
    if settings.time_budget <= 0:
        raise ConfigError(f"time_budget muss größer als 0 sein, ist {settings.time_budget}")
    return settings
