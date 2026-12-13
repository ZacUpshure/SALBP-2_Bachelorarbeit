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

Vorhergehende KI-gestützte Arbeiten an RPW, Zufallsstart, Simulated Annealing,
MIP-Modell und Runner sind in den früheren Gesprächen dokumentiert
(Verweise „convo 1–5“ in der Ausarbeitung).

## Ausführen

```bash
cd salbp_2/src/salbp_2
python pipeline_controller.py --data <Ordner mit .alb-Dateien> --m 7 --seed 42

cd salbp_2
python -m unittest discover -s tests -v
```
