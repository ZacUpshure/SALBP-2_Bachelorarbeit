# Pylance-Typen in evaluation_job.py

Folder: -Users-aaronengelmann-Desktop-bachelorarbeit-code

## You (2026-12-13 17:59 UTC)

<ide_opened_file>The user opened the file /Users/aaronengelmann/Desktop/bachelorarbeit_code/SALBP-2_Bachelorarbeit/salbp_2/src/salbp_2/evaluation_job.py in the IDE. This may or may not be related to the current task.</ide_opened_file>

kannst du hier nur die ganzen pylance typen hinzufügen

## Claude (2026-12-13 17:59 UTC)

_[used tool: Read]_

## Claude (2026-12-13 17:59 UTC)

_[used tool: Bash]_

## Claude (2026-12-13 17:59 UTC)

Ich habe die Typen in [evaluation_job.py](SALBP-2_Bachelorarbeit/salbp_2/src/salbp_2/evaluation_job.py) ergänzt. Geprüft habe ich sie nicht, Pylance habe ich nicht laufen lassen.

- **`Result`:** Ein neues `TypedDict` mit `instance: str`, `variant: str` und `c: int`.
- **`InstanceRow`:** Ein neues `TypedDict` mit `instance: str`, `c_rpw: float` und `c_random: float`.
- **`per_instance`:** Die Signatur ist jetzt `list[Result] -> list[InstanceRow]`, und `rows` ist als `list[InstanceRow]` annotiert.
- **`summary`:** Die Signatur ist jetzt `list[InstanceRow] -> dict[str, float]`. Der Rückgabetyp ist eine Annahme, weil die Funktion noch keinen Rumpf hat. Passe ihn an, sobald du das Ergebnis festlegst.

An der Logik habe ich nichts geändert.
