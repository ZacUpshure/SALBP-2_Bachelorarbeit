# KI-Nutzung im Quelltext

Übersicht, welche Teile des Quelltexts mit KI-Unterstützung entstanden sind.
Jede vollständig oder teilweise generierte Datei trägt zusätzlich einen
Kopfkommentar `KI-GENERIERT`.

Werkzeug: Claude (Anthropic), Modell Claude Opus 5.5, im Projekt „Bachelor_Arbeit“.
Die vollständige Kommunikation wird separat dokumentiert und mit der Arbeit abgegeben.

## Sitzung vom 12.–14.12.2026

**Grund für die KI-Generierung ab dem 14.12.2026:** Die geplante Bearbeitungszeit
für die Implementierung war zu diesem Zeitpunkt abgelaufen. Die Kernverfahren
(RPW, Zufallsstartlösung, Simulated Annealing) und die Auswertungsfunktionen
lagen bereits vor. Der danach noch fehlende Quelltext (Export, Protokollierung,
Tests, Einbindung im Pipeline-Controller) wurde deshalb vollständig KI-generiert
und vom Autor geprüft.

| Datei / Funktion | Entstehung | Rolle des Autors |
|---|---|---|
| `evaluation_job.py`: `per_instance`, `lower_bound`, `summary`, `Result`, `InstanceRow` | vom Autor geschrieben | KI als Tutor: Aufgabenstellung, Hinweise, Gerüste (Schleifenstruktur), Prüfung und Korrektur der Versuche |
| `export_job.py` | vollständig KI-generiert | Aufteilung Auswertung/Export nach Entwurf des Autors (Kapitel 3), Auftrag und Prüfung |
| `logger_setup.py` | vollständig KI-generiert | Auftrag und Prüfung |
| `pipeline_controller.py` | KI-überarbeitet (Kommandozeile, Aufruf von Auswertung, Export, Protokollierung) | Ablauf und Komponenten nach Entwurf des Autors |
| `tests/test_salbp2.py` | vollständig KI-generiert | Auftrag; Handbeispiel und Testwerte stammen aus der gemeinsamen Arbeit an der Auswertung |
| `.gitignore` | KI-generiert | – |
| Ordnerstruktur (`data/`, `solvers/`, `experiment/`, `evaluation/`, `export/`, `pipeline/`) | Umstrukturierung KI-generiert: Dateien verschoben, Importzeilen angepasst, `__init__.py` angelegt; Inhalte der Dateien unverändert | Ordnerstruktur nach Tabelle 3.1 der Ausarbeitung (Entwurf des Autors) |
| `py.typed`, Typangaben in `tests/test_salbp2.py` | KI-generiert (Behebung von Pylance-Meldungen im strengen Modus) | Auftrag und Prüfung |
| `experiment/config_loader.py`, `experiment.toml`, Konfigurationsteil in `pipeline_controller.py` | KI-generiert | Auftrag (Variante „Konfigurationsdatei“ ausgewählt) und Prüfung |

Vorhergehende KI-gestützte Arbeiten an RPW, Zufallsstart, Simulated Annealing,
MIP-Modell und Runner sind in den früheren Gesprächen dokumentiert
(Verweise „convo 1–5“ in der Ausarbeitung).

## Ausführen

```bash
cd salbp_2
uv run salbp-2 --config experiment.toml            # Einstellungen aus der Datei
uv run salbp-2 --config experiment.toml --seed 5   # einzelnen Wert überschreiben
uv run salbp-2 --data <Ordner mit .alb-Dateien> --m 7 --seed 42
# oder ohne uv:
PYTHONPATH=src python -m salbp_2.pipeline.pipeline_controller --data <Ordner> --m 7

python -m unittest discover -s tests -v
```
