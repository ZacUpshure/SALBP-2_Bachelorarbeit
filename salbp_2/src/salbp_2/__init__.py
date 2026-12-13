"""SALBP-2: Simulated Annealing mit RPW- und Zufallsstartlösung.

Ordnerstruktur nach Tabelle 3.1 der Ausarbeitung:
    data/        Parser, Instanz, Vorranggraph
    solvers/     RPW, Zufallsstartlösung, Simulated Annealing, MIP
    experiment/  Runner, Konfiguration
    evaluation/  Auswertung, Kennzahlen
    export/      Export, Protokollierung
    pipeline/    Steuerung des Ablaufs
"""


def main() -> None:
    """Einstiegspunkt für den Befehl `salbp-2` (siehe pyproject.toml)."""
    from salbp_2.pipeline.pipeline_controller import main as run

    run()
