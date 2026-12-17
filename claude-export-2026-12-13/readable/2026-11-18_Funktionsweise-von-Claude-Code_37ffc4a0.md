# Funktionsweise von Claude Code

Folder: -Users-aaronengelmann

## You (2026-11-18 09:15 UTC)

wie funktioniert claude code ?

## Claude (2026-11-18 09:16 UTC)

Claude Code ist ein KI-Agent, der in deinem Terminal läuft (es gibt auch Desktop-App, Web und IDE-Erweiterungen). Das Prinzip ist eine Schleife:

1. **Du gibst eine Aufgabe in normaler Sprache**, zum Beispiel "Behebe den Bug im Login" oder "Erkläre mir dieses Projekt".
2. **Das Modell plant und wählt Werkzeuge.** Dazu gehören Dateien lesen, suchen, bearbeiten und schreiben, Shell-Befehle ausführen (Tests, Git, Build) und im Web recherchieren.
3. **Claude Code führt das Werkzeug aus** und gibt das Ergebnis ans Modell zurück.
4. **Das wiederholt sich**, bis die Aufgabe erledigt ist. Das Modell liest den Code, ändert ihn, lässt Tests laufen, sieht Fehler und korrigiert sie.

**Wichtige Bausteine**
- **Berechtigungen:** Aktionen wie Dateien ändern oder Befehle ausführen musst du bestätigen. Du kannst bestimmte Aktionen dauerhaft erlauben oder verbieten (`/permissions`, `settings.json`).
- **Kontext:** Claude liest Dateien bei Bedarf und nutzt `CLAUDE.md` als Projektanleitung, zum Beispiel für Konventionen und Build-Befehle. Wird das Gespräch zu lang, wird es automatisch zusammengefasst.
- **Memory:** Es kann sich Dinge über Sitzungen hinweg merken.
- **Erweiterbarkeit:**
  - **Skills und Slash-Befehle** wie `/init` oder `/code-review` für wiederkehrende Abläufe.
  - **Subagenten**, die Teilaufgaben parallel in eigenem Kontext erledigen.
  - **MCP-Server**, die externe Dienste anbinden (GitHub, Datenbanken, Docs).
  - **Hooks**, die bei bestimmten Ereignissen automatisch Befehle ausführen.
- **Modelle:** Es läuft auf Claude-Modellen, die du mit `/model` wechseln kannst.

**Erste Schritte**
- Im Projektordner `claude` starten.
- `/init` erzeugt eine `CLAUDE.md` für dein Projekt.
- Aufgaben konkret formulieren und das Ergebnis prüfen. Mit `/help` siehst du alle Befehle.

Wenn du etwas Bestimmtes wissen willst, etwa Hooks, MCP oder Berechtigungen, sag Bescheid, dann gehe ich genauer darauf ein.
