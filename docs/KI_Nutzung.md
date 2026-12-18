# KI-Nutzung im Quelltext

Übersicht, welche Teile des Quelltexts mit KI-Unterstützung entstanden sind.
Jede vollständig oder teilweise generierte Datei trägt zusätzlich einen
Kopfkommentar `KI-GENERIERT`.

Werkzeug: Claude (Anthropic), Modell Claude Opus 5.5, im Projekt „Bachelor_Arbeit“.
Die vollständige Kommunikation liegt im Repository
[bachelor_thesis_salbp2_ai_sources](https://github.com/ZacUpshure/bachelor_thesis_salbp2_ai_sources). Jeder Chat hat dort eine feste ID
(K01, K02, …). Kommentare im Quelltext (`# KI: Kxx`) und die Spalte „Beleg“ unten
verweisen auf diese IDs.

## Sitzung vom 12.–14.12.2026 (K18)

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
(K01–K17, siehe Tabelle unten).

## Frühere KI-Anteile (22.11.–13.12.2026)

Diese Anteile entstanden vor der Sitzung vom 12.–14.12.2026. Die Gespräche
liegen im KI-Quellen-Repository (siehe oben). Im Quelltext sind sie mit Kommentaren
`# KI: Kxx` gekennzeichnet.

| Datei / Funktion | Entstehung | Beleg |
|---|---|---|
| `data/parser.py`: `sort_key` in `parse_folder` | KI-generiert (Gemini) | K20 (Chat nicht gesichert) |
| `solvers/rpw_solver.py`: `task_assignment_c` | KI-generiert: erste Version des Autors von Claude Sonnet 5.5 überarbeitet und übernommen (29.11.2026) | K06 |
| `data/utils.py`: `dict_to_list`, `is_valid` | KI-generiert (Claude, 07.12.2026) | K15 |
| `experiment/experiment_runner.py` | teilweise KI-generiert (Claude, 07.12.2026): Typangabe `dict[str, Any]`, Rückgabe `{"config", "results"}`, `tqdm`, Prüfblock, MIP-Block (auskommentiert); Ablauf und Felder vom Autor | K15 |
| `solvers/random_solver.py` | KI-gestützt: Gerüst mit Lücken (`TODO 1–3`, `C–F`) von Claude, Lücken vom Autor gefüllt (07.12.2026) | K16 |
| `solvers/mip_solver.py` | vollständig KI-generiert (Claude); später von Claude angepasst (28.11. und 07.12.2026: Zeitlimit-Fehler, Typangaben, Umstellung auf `Instance`, `validate`). Im Experiment nicht verwendet, mit der Betreuerin abgesprochen; Vergleichswert ist die untere Schranke LC | K14, K16 |
| `demo.py`: MIP-Teil | KI-generiert (Claude, 07.12.2026) | K16 |
| `solvers/sa_solver.py` (frühere Fassung) | KI-Fehlerbehebung (Claude, 01.12.2026): vier Fehler direkt behoben (`import time`, `.items()` in `objective`, `rng` als Parameter, Nachfolger statt Paarliste für `is_feasible`); Datei danach vom Autor überarbeitet, erhalten sind `.items()` und die Übergabe von `succ` | K14 |
| `evaluation/evaluation_job.py`: `Result`, `InstanceRow` | KI-generiert (Claude, 13.12.2026, Pylance-Typen) | K17 |
| `solvers/rpw_solver.py`: `rpw`, `rpw_all`, `solve_salbp2`; `solvers/sa_solver.py`: `list_to_dict`, `objective`, `bounds`, `shift_neighbor`, `is_feasible` | vom Autor geschrieben, KI als Tutor (Fragen, Hinweise, Testdaten) | K07, K11, K12 |
| Vorlagen aus dem Web | `iterative_dfs` (DataCamp), `custom_sort` (GeeksforGeeks), Hauptschleife von `simulated_annealing` (GeeksforGeeks) | Links im Code |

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
