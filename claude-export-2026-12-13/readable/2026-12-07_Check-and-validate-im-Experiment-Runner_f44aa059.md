# Check and validate im Experiment Runner

Folder: -Users-aaronengelmann-Desktop-bachelorarbeit-code

## You (2026-12-07 14:00 UTC)

<ide_opened_file>The user opened the file /Users/aaronengelmann/Desktop/bachelorarbeit_code/SALBP-2_Bachelorarbeit/salbp_2/src/salbp_2/experiment_runner.py in the IDE. This may or may not be related to the current task.</ide_opened_file>

kannst du mir helfen zu verstehen was das problem ist in dem bereich check and validate ? hier im experiment runner ?

## Claude (2026-12-07 14:00 UTC)

_[used tool: Read]_

## Claude (2026-12-07 14:00 UTC)

_[used tool: Bash]_

## Claude (2026-12-07 14:01 UTC)

Im Block "Check and Validate" passen die Datentypen nicht zusammen, und `validate` ist in dieser Datei gar nicht bekannt.

**1. `validate` ist nicht importiert**
Die einzige Funktion mit diesem Namen steht in [mip_solver.py:192](mip_solver.py#L192), importiert wird aber nur `solve_salbp2_mip`.

**2. `validate` erwartet andere Argumente**
```python
def validate(result: MIPResult, instance: Instance, m: int)   # Definition
validate(instance, m, c_rpw_sa, a_rpw_sa)                     # dein Aufruf
```
Sie ist nur für das MIP-Ergebnis gebaut, ein bloßer Import reicht also nicht.

**3. Die Rückgabe von SA ist vertauscht**
`simulated_annealing` gibt `(best, best_score)` zurück, also **erst die Zuordnung, dann die Taktzeit** ([sa_solver.py](sa_solver.py)). Du entpackst es andersherum:
```python
c_rpw_sa, a_rpw_sa = rpw_sa     # falsch
a_rpw_sa, c_rpw_sa = rpw_sa     # richtig
```
Python meldet hier keinen Fehler, die Werte landen nur still in den falschen Variablen.

**4. Zwei verschiedene Formate für die Zuordnung**

| Woher | Format | Beispiel |
|---|---|---|
| SA | `dict` Task → Station | `{1: 0, 2: 0, 3: 1}` |
| RPW, Zufall, MIP, `validate` | Liste pro Station | `[[1, 2], [3]]` |

Das SA-Ergebnis muss vor dem Prüfen also zurückgewandelt werden.

## Lösungsvorschlag

Eine Prüffunktion, die direkt mit der Zuordnung arbeitet, z. B. in [utils.py](utils.py):

```python
def dict_to_list(solution: dict[int, int], m: int) -> list[list[int]]:
    stations: list[list[int]] = [[] for _ in range(m)]
    for task, station in solution.items():
        stations[station].append(task)
    return stations

def is_valid(assignment: list[list[int]], c: float, task_times: dict[int, int],
             precedence: list[tuple[int, int]], m: int) -> bool:
    if len(assignment) != m:
        return False
    assigned = [t for station in assignment for t in station]
    if sorted(assigned) != sorted(task_times):          # jede Task genau einmal
        return False
    station_of = {t: k for k, station in enumerate(assignment) for t in station}
    if any(station_of[a] > station_of[b] for a, b in precedence):   # Vorrang
        return False
    return max(sum(task_times[t] for t in s) for s in assignment) == c   # Taktzeit stimmt
```

Im Runner dann (mit `from utils import dict_to_list, is_valid`):

```python
sol, c = rpw_sa
assignment = dict_to_list(sol, m)
if not is_valid(assignment, c, task_times, prec, m):
    raise ValueError(f"Ungültige Lösung: {instance.name}, SA-RPW")
```

Für `random_sa` geht es genauso.

## Weitere Fehler in der Datei
- [Zeile 12–13](experiment_runner.py#L12-L13): `list[]` ist ein Syntaxfehler, damit startet die Datei gar nicht. Nimm `list[dict]`.
- [Zeile 72](experiment_runner.py#L72): `inst.name` muss `instance.name` heißen.
- `res_mip` wird berechnet, aber nie an `results` angehängt. Dort kannst du das vorhandene `validate(res_mip, instance, m)` nutzen. Prüfe vorher, ob `res_mip.assignment` nicht `None` ist, denn bei Zeitlimit ohne Lösung ist das kein Programmfehler.

Ich habe nichts geändert. Wenn du willst, baue ich die Korrekturen ein.

## You (2026-12-07 15:11 UTC)

<ide_selection>The user selected the lines 61 to 66 from /Users/aaronengelmann/Desktop/bachelorarbeit_code/SALBP-2_Bachelorarbeit/salbp_2/src/salbp_2/experiment_runner.py:
results.append({
           "instance": instance.name,
           "variant": "SA-RPW",
           "c": c_rpw_sa,
           "assignment": a_rpw_sa,
        })

This may or may not be related to the current task.</ide_selection>

hier append ist partially unkown :

<pasted_content id="e86e">
results.append({
           "instance": instance.name,
           "variant": "SA-RPW",
           "c": c_rpw_sa,
           "assignment": a_rpw_sa,
        })
</pasted_content id="e86e">

das will ich auch fixen

## Claude (2026-12-07 15:11 UTC)

_[used tool: Read]_

## Claude (2026-12-07 15:11 UTC)

_[used tool: Bash]_

## Claude (2026-12-07 15:11 UTC)

Der Typ ist korrigiert, und die `append`-Meldung sollte damit verschwinden. Die Datei ist syntaktisch korrekt. Ausgeführt habe ich sie nicht, und Pylance habe ich nicht erneut geprüft.

**Die eigentliche Änderung** in [experiment_runner.py](experiment_runner.py):
```python
from typing import Any

def run_experiment(...) -> list[dict[str, Any]]:
    results: list[dict[str, Any]] = []
```
`dict[str, Any]` heißt: Die Schlüssel sind Strings, die Werte dürfen verschieden sein (Name, Zahl, Liste).

**Außerdem geändert:**
- Der `SA-Zufall`-Block ist jetzt wie dein `SA-RPW`-Block aufgebaut. Damit sind die vertauschte Rückgabe, der falsche `validate`-Aufruf und `inst.name` behoben.
- Bei `SA-RPW` wird als `"assignment"` jetzt die geprüfte Liste gespeichert statt des `dict`, damit alle Ergebnisse dasselbe Format haben.
- Den Import von `validate` habe ich entfernt, weil ihn gerade nichts benutzt.

Offen ist noch das MIP-Ergebnis: `res_mip` wird berechnet, aber nicht an `results` angehängt. Dafür brauchst du `validate` dann wieder.

## You (2026-12-07 15:13 UTC)

<ide_opened_file>The user opened the file /Users/aaronengelmann/Desktop/bachelorarbeit_code/SALBP-2_Bachelorarbeit/salbp_2/src/salbp_2/experiment_runner.py in the IDE. This may or may not be related to the current task.</ide_opened_file>

füg das MIP-Ergebnis auch noch zu results hinzu

## Claude (2026-12-07 15:13 UTC)

_[used tool: Bash]_

## Claude (2026-12-07 15:13 UTC)

Das MIP-Ergebnis wird jetzt pro Instanz als dritter Eintrag mit `"variant": "MIP"` an `results` angehängt, am Ende der Schleife in [experiment_runner.py:83](experiment_runner.py#L83). `validate` ist dafür wieder importiert. Die Syntax ist geprüft, ausgeführt habe ich die Datei nicht.

- **Keine Lösung gefunden:** Wenn der Solver zum Beispiel ins Zeitlimit läuft, wird trotzdem ein Eintrag gespeichert, mit `c = None` und `assignment = None`. So fehlt die Instanz nicht in deiner Auswertung. Beim Berechnen von Mittelwerten oder Abweichungen musst du `None` abfangen.
- **Zusätzliche Felder:** `status`, `gap` und `runtime` gibt es nur beim MIP. Du brauchst `status`, um in der Arbeit `OPTIMAL` (bewiesen optimal) von `FEASIBLE` (nur die beste Lösung im Zeitlimit) zu unterscheiden.

Wenn du die Ergebnisse als CSV speichern willst, sollten die SA-Einträge dieselben Felder bekommen, vor allem `runtime` für den Laufzeitvergleich.

## You (2026-12-07 15:19 UTC)

<ide_opened_file>The user opened the file /Users/aaronengelmann/Desktop/bachelorarbeit_code/SALBP-2_Bachelorarbeit/salbp_2/src/salbp_2/experiment_runner.py in the IDE. This may or may not be related to the current task.</ide_opened_file>

kannst du den expirement runner reviewn ? ich will keine major umbauten haben aber gibt es hier noch teile die nicht im experiment beachtet werden und die aber für das experiment wichtig sind ?

## Claude (2026-12-07 15:19 UTC)

_[used tool: Bash]_

## Claude (2026-12-07 15:19 UTC)

Ja, für die Auswertung fehlt noch einiges. Alles lässt sich ohne großen Umbau ergänzen. Ich habe nur den Code gelesen, nichts ausgeführt oder geändert.

## Wichtig für die Aussagekraft

**1. Die Startlösungen werden nicht gespeichert**
`c_rpw` und `c_random` werden berechnet, landen aber nicht in `results` (`c_random` wird gar nicht benutzt). Ohne sie kannst du nicht zeigen, **wie viel SA gegenüber dem Start verbessert**. Das sind zwei weitere `results.append`.

**2. Nur ein Seed**
SA ist zufallsabhängig, ein einzelner Lauf kann Glück oder Pech sein. Üblich ist eine Schleife über mehrere Seeds (z. B. 10), mit Bestwert, Mittelwert und Streuung in der Auswertung. Der Seed gehört dann in jeden Eintrag. RPW und MIP reichen einmal pro Instanz.

**3. Beide SA-Läufe teilen sich ein `rng`**
`SA-Zufall` startet dort, wo `SA-RPW` aufgehört hat. Es ist zwar reproduzierbar, aber ein Lauf allein lässt sich nicht nachstellen. Gib jedem ein eigenes `random.Random(seed)`.

**4. Keine Laufzeit für SA**
Nur beim MIP wird `runtime` gespeichert. Miss die SA-Läufe mit `time.perf_counter()`.

**5. `time_budget` gilt nur für das MIP**
SA läuft mit den Standardwerten (`initial_temp=100`, `cooling_rate=0.95`, `iterations_per_temp=100`), also rund 22.500 Iterationen. Dein Kommentar oben nennt `T0, alpha, L, time_budget` als Konfiguration, übergeben wird davon aber nichts. Kläre, was dein Versuchsplan vorsieht:
- **Gleiches Zeitbudget für SA und MIP:** SA braucht dann ein Zeitlimit.
- **Feste Iterationszahl:** Dann reicht es, die Parameter durchzureichen und in der Arbeit zu nennen.

## Sinnvoll für die Auswertung

- **`lower_bound` vom MIP speichern:** Wenn das MIP nicht `OPTIMAL` erreicht, kannst du SA immer noch gegen diese Schranke vergleichen.
- **`m` und `instance.n` speichern:** Damit kannst du nach Problemgröße gruppieren.
- **Mehrere `m`:** Aktuell gilt ein `m` pro Aufruf. Du kannst die Funktion auch einfach mehrmals aufrufen, dann muss `m` aber im Eintrag stehen.

## Noch nicht vorhanden
Ich sehe keine Stelle, die `run_experiment` aufruft. Es fehlt also ein kleines Startskript, das die Instanzen mit `parse_folder` lädt und `results` als CSV speichert. Speichere am besten nach jeder Instanz, damit bei einem Abbruch nicht alles weg ist.

Ich würde mit **1, 3, 4 und den zusätzlichen Feldern** anfangen, das sind wenige Zeilen. Für 2 und 5: Was steht dazu in deinem Versuchsplan (Anzahl Seeds, Zeitbudget für SA)?

## You (2026-12-07 15:34 UTC)

<ide_opened_file>The user opened the file /Users/aaronengelmann/Desktop/bachelorarbeit_code/SALBP-2_Bachelorarbeit/salbp_2/src/salbp_2/experiment_runner.py in the IDE. This may or may not be related to the current task.</ide_opened_file>

das soll in dem evaluation job passieren, nicht hier, der führt nur aus und sammelt daten ("wie viel SA gegenüber dem Start verbessert.") die startlösungen habe ich hinzugefügt sowie das time_budget für den MIP eintrag. du hast recht was 3. und lower_bound angeht, ich denke noch darüber nach. aber an sich als lean version geht es jetzt oder ? die essentiellen informationen sind da?

## Claude (2026-12-07 15:34 UTC)

_[used tool: Read]_

## Claude (2026-12-07 15:34 UTC)

Fast. Der Ablauf passt und die Lösungsqualität lässt sich damit auswerten. Du hast recht, dass die Verbesserung gegenüber dem Start in die Auswertung gehört, und die Rohdaten dafür sind jetzt da.

Zwei Dinge würde ich noch ergänzen, weil der Evaluation Job sie **nachträglich nicht rekonstruieren kann**:

**1. `m` und `seed` in jedem Eintrag**
Sobald du die Funktion mit anderem `m` oder `seed` erneut aufrufst und die Ergebnisse zusammenführst, kannst du die Zeilen sonst nicht mehr unterscheiden.
```python
"m": m,
"seed": seed,    # bei SA-RPW und SA-Zufall; beim MIP reicht "m"
```

**2. Laufzeit für SA**, falls du in der Arbeit Laufzeiten vergleichst (bei Heuristik gegen MIP ist das meist der Fall):
```python
import time

start = time.perf_counter()
rpw_sa = simulated_annealing(...)
rpw_runtime = time.perf_counter() - start
```
Dasselbe für `random_sa`, dann jeweils `"runtime": ...` in den Eintrag.

Zu deinen offenen Punkten:
- **Eigenes `rng`:** Die Ergebnisse sind auch jetzt reproduzierbar, solange du den ganzen Lauf wiederholst. Die Korrektur ist aber nur eine Zeile (`rng=random.Random(seed)` in beiden Aufrufen). Mach sie **vor** den endgültigen Läufen, weil sich dadurch die Werte von `SA-Zufall` ändern.
- **`lower_bound`:** `gap` speicherst du schon, daraus ließe sich die Schranke ungefähr zurückrechnen. Direkt speichern (`"lower_bound": res_mip.lower_bound`) ist trotzdem sauberer.

Mit `m`, `seed` und gegebenenfalls der SA-Laufzeit ist es als schlanke Version vollständig.

## You (2026-12-07 15:36 UTC)

ich will auch unbedingt m und seed angeben aber ich hätte gerne eine variante um das zu machen ohne dass es in jedem eintrag redundant ist sondern dass man sagen kann dieses experiment wurde mit m und seed durchgeführt also übergeordnet

## Claude (2026-12-07 15:37 UTC)

Gib statt der Liste ein `dict` zurück, mit der Konfiguration einmal oben und den Ergebnissen darunter. An der Schleife ändert sich nichts, nur an zwei Stellen in [experiment_runner.py](experiment_runner.py):

**Signatur** (Zeile 13):
```python
def run_experiment(all_instances: list[Instance], m: int, seed: int, time_budget: float) -> dict[str, Any]:
```

**Rückgabe** (am Ende):
```python
    return {
        "config": {
            "m": m,
            "seed": seed,
            "time_budget": time_budget,
        },
        "results": results,
    }
```

`"time_budget": time_budget` kannst du dann aus dem MIP-Eintrag löschen, denn es steht jetzt in `config`.

So greifst du im Evaluation Job darauf zu:
```python
experiment = run_experiment(instances, m=7, seed=42, time_budget=100)
experiment["config"]["m"]
experiment["results"]
```

Als JSON gespeichert bleibt diese Struktur erhalten:
```python
import json

with open(f"results_m{m}_seed{seed}.json", "w") as f:
    json.dump(experiment, f, indent=2)
```

Ein Aufruf entspricht damit einem Experiment mit genau einem `m` und `seed`, am besten in einer eigenen Datei. Falls du die SA-Parameter (`initial_temp`, `cooling_rate`, `iterations_per_temp`) später variierst, gehören sie auch in `config`.

## You (2026-12-07 17:14 UTC)

so also Experiment runner läuft stabil, jetzt möchte ich den evaluation job bauen kannst du nochmal in main.pdf schauen welche auswertungen sich für meinen usecase anbieten würden ?

## Claude (2026-12-07 17:14 UTC)

_[used tool: Bash]_

## Claude (2026-12-07 17:14 UTC)

_[used tool: Read]_

## Claude (2026-12-07 17:15 UTC)

Bevor ich Auswertungen vorschlage, prüfe ich, welche Instanzgrößen und Ordnungsstärken dein Datensatz hergibt.

## Claude (2026-12-07 17:15 UTC)

_[used tool: Bash]_

## Claude (2026-12-07 17:15 UTC)

Deine Forschungsfrage (Kapitel 1) gibt die Auswertung vor: **Wie stark verbessert eine RPW-Startlösung das SA-Ergebnis gegenüber einer zufälligen, bei gleichem Zeitbudget, und ab welcher Instanzgröße lässt der Effekt nach?**

## Zwei Lücken, die zuerst geklärt werden müssen

**1. SA hat kein Zeitbudget.** Die Forschungsfrage und dein Ablaufdiagramm ("Zeitbudget erreicht oder eingefroren?") verlangen eines, im Code stoppt SA aber nur bei `min_temp`. Beide Varianten bekommen so gleich viele Temperaturstufen, was ein fairer Vergleich sein kann. Dann solltest du aber "gleiches Iterationsbudget" schreiben oder das Zeitlimit einbauen.

**2. Alle 525 Instanzen haben n=50.** "Ab welcher Instanzgröße" lässt sich damit nicht beantworten. Entweder nimmst du weitere Größen aus dem Otto-Benchmark dazu (z. B. n=20 und n=100), oder du änderst die Frage. Dein Datensatz variiert dafür die **Ordnungsstärke**: etwa 0,2 (225 Instanzen), 0,6 (225) und 0,9 (75).

## Auswertungen

Pro Instanz, `m` und Seed vergleichst du die beiden SA-Läufe direkt miteinander.

| Priorität | Auswertung | Beantwortet |
|---|---|---|
| Kern | Relative Differenz `(c_zufall − c_rpw) / c_zufall` | Wie groß ist der Effekt? |
| Kern | Anzahl besser / gleich / schlechter für SA-RPW | Wie oft hilft RPW? |
| Kern | Abweichung zur Referenz `(c − c_ref) / c_ref` je Variante, inklusive reinem RPW | Wie gut ist jedes Verfahren? |
| Kern | Alles gruppiert nach Ordnungsstärke, `m` und ggf. `n` | Wann lässt der Effekt nach? |
| Sinnvoll | Wilcoxon-Vorzeichen-Rang-Test auf den Paaren | Ist der Unterschied zufällig? |
| Sinnvoll | Verbesserung von Start zu Ende je Variante | Holt SA den schlechten Start auf? |
| Sinnvoll | Anteil `OPTIMAL` beim MIP und dessen Laufzeit | Wie belastbar ist die Referenz? |

**Referenz `c_ref`:** Bei `OPTIMAL` ist es das MIP-`c`. Sonst nimmst du `lower_bound` (aufgerundet) und weist diese Fälle getrennt aus, weil die Abweichung dann nur eine Obergrenze ist. Dafür **muss `lower_bound` im Runner gespeichert werden**.

Für die Gruppierung nach Ordnungsstärke kann der Evaluation Job den Wert aus den `.alb`-Dateien lesen, `parser.py` überspringt ihn bisher.

## Vorschlag zum Start
Eine Funktion `evaluate(experiment)`, die pro Instanz eine Zeile mit den Kennzahlen erzeugt, und eine zweite, die je Gruppe zusammenfasst. Test und Diagramme kommen danach.

Wie willst du die zwei Lücken lösen? Die Kennzahlen kann ich unabhängig davon schon bauen.

## You (2026-12-07 17:36 UTC)

<ide_opened_file>The user opened the file /Users/aaronengelmann/Desktop/bachelorarbeit_code/SALBP-2_Bachelorarbeit/salbp_2/src/salbp_2/pipeline_controller.py in the IDE. This may or may not be related to the current task.</ide_opened_file>

kannst du mir zeigen wie ich zb den ersten eintrag aus aus der experiment liste accesse

## Claude (2026-12-07 17:36 UTC)

_[used tool: Bash]_

## Claude (2026-12-07 17:36 UTC)

Es ist keine Liste, sondern ein `dict` mit `"config"` und `"results"`. Die Liste steckt unter `"results"`:

```python
first = experiment_1["results"][0]
print(first)                 # der ganze erste Eintrag
print(first["instance"])     # Name der Instanz
print(first["variant"])      # "SA-RPW"
print(first["c"])            # Taktzeit

print(experiment_1["config"]["m"])   # 7
```

Deine Schleife `for exp in experiment_1` gibt nur die Schlüssel `config` und `results` aus. Über alle Einträge läufst du so:

```python
for entry in experiment_1["results"]:
    print(entry["instance"], entry["variant"], entry["c"])
```

Zum Ausprobieren würde ich nur wenige Instanzen laufen lassen, sonst wartest du bei jedem Test auf alle 525:

```python
experiment_1 = run_experiment(all_instances[:3], m=7, seed=42, time_budget=100)
```

Mir ist außerdem aufgefallen, dass in [experiment_runner.py](experiment_runner.py) mindestens ein Teil des MIP-Blocks auskommentiert ist. Falls das nur zum schnellen Testen war, denk vor den echten Läufen daran, ihn wieder zu aktivieren.

## You (2026-12-07 17:49 UTC)

<ide_opened_file>The user opened the file /Users/aaronengelmann/Desktop/bachelorarbeit_code/SALBP-2_Bachelorarbeit/salbp_2/src/salbp_2/pipeline_controller.py in the IDE. This may or may not be related to the current task.</ide_opened_file>

das ist zb die form aus der ein eintrag besteht in der ausgabe. jetzt ist die frage, wie greift man daruf zu um diese ganzen berechnungen zu machen ? weil ich habe jetzt in dem pipeline controller die daten geparsed, den experiment runner darauf ausgeführt und möcht jetzt den evaluation job bauen. denn ich dann wieder in der pipeline aufrufen kann und womit ich wieder daten sammle über die berechneten werte um schlussendlich am ende auch eine statistische auswertung damit machen zu können.

## Claude (2026-12-07 17:49 UTC)

Ich lege dir den Evaluation Job als neue Datei an und teste ihn mit Beispieldaten. Den Pipeline Controller ändere ich nicht.

## Claude (2026-12-07 17:49 UTC)

_[used tool: Bash]_

## Claude (2026-12-07 17:49 UTC)

_[used tool: Bash]_

## Claude (2026-12-07 17:49 UTC)

Die Datei `evaluation_job.py` gibt es schon, sie ist aber leer. Ich fülle sie.

## Claude (2026-12-07 17:49 UTC)

_[used tool: Bash]_

## Claude (2026-12-07 17:49 UTC)

Der Evaluation Job steht jetzt in [evaluation_job.py](evaluation_job.py). Mit Beispieldaten läuft er, mit deinen echten Ergebnissen habe ich ihn noch nicht getestet.

## Das Prinzip beim Zugriff
Jede Instanz hat mehrere Einträge in `results`, für einen Vergleich brauchst du sie aber nebeneinander. Deshalb wird zuerst gruppiert:

```python
by_instance[name]["SA-RPW"]["c"]
by_instance[name]["SA-Zufall"]["c"]
```

Danach ist jede Kennzahl eine einfache Rechnung.

- **`evaluate(experiment)`** liefert eine Zeile pro Instanz. Das sind die Daten für deine Statistik.
- **`summarize(rows)`** fasst die Zeilen zusammen: besser/gleich/schlechter, mittlere Differenz und Abweichung zur Referenz.

## Aufruf im Pipeline Controller
```python
import json
from evaluation_job import evaluate, summarize

rows = evaluate(experiment_1)
summary = summarize(rows)
print(summary)

with open("evaluation_m7_seed42.json", "w") as f:
    json.dump({"config": experiment_1["config"], "summary": summary, "rows": rows}, f, indent=2)
```
Speichere auch `experiment_1` selbst als JSON. Dann kannst du die Auswertung ändern, ohne das Experiment neu laufen zu lassen.

## Für die Abweichung zur Referenz
Die `dev_...`-Werte bleiben `None`, solange keine Referenz da ist. Dafür muss in [experiment_runner.py](experiment_runner.py) der MIP-Block aktiv sein. Für Fälle ohne `OPTIMAL` braucht er zusätzlich:

```python
"lower_bound": res_mip.lower_bound,
```

## Statistischer Test später
Die Zeilen enthalten schon die Paare für den Wilcoxon-Test (braucht `scipy`):
```python
from scipy.stats import wilcoxon

wilcoxon([r["c_sa_rpw"] for r in rows], [r["c_sa_random"] for r in rows])
```
Sind alle Paare gleich, ist der Test nicht aussagekräftig. Schau dir deshalb zuerst `equal` in der Zusammenfassung an.

## You (2026-12-08 21:27 UTC)

da ja jetzt für 500 instanzen 3 verscheidene verfahren angewendet werden dauert es schon ziemlich lange, was bräuchte man um eine loading bar zu implementieren die im terminal mitlaufen so ein bischen wie bei bash scripts wo man zu mindest sieht wie schnell der vorgang läuft ?

## Claude (2026-12-08 21:27 UTC)

Dafür reicht die Bibliothek `tqdm`. Installiere sie im Projektordner (dort, wo die `pyproject.toml` liegt):

```bash
cd SALBP-2_Bachelorarbeit/salbp_2
uv add tqdm
```

Dann änderst du in [experiment_runner.py](experiment_runner.py) nur den Import und die Schleifenzeile:

```python
from tqdm import tqdm

for instance in tqdm(all_instances, desc="Experiment", unit="Instanz"):
```

Im Terminal sieht das ungefähr so aus:
```
Experiment:  23%|████▌               | 121/525 [14:02<46:51,  6.96s/Instanz]
```
Du siehst also Fortschritt, bisherige Zeit, geschätzte Restzeit und Dauer pro Instanz. Die Schätzung schwankt, weil das MIP je nach Instanz sehr unterschiedlich lange braucht.

Wenn du auch sehen willst, welche Instanz gerade läuft:
```python
progress = tqdm(all_instances, desc="Experiment", unit="Instanz")
for instance in progress:
    progress.set_postfix_str(instance.name)
```

**Zur Laufzeit:** Mit `time_budget=100` kann allein das MIP im schlechtesten Fall 525 × 100 s ≈ 14,6 Stunden brauchen. Im Moment gehen alle Ergebnisse verloren, wenn der Lauf vorher abbricht. Vor dem großen Lauf würde ich deshalb jedes Ergebnis direkt nach der Instanz in eine Datei schreiben. Das kann ich dir zeigen, wenn du willst.

## You (2026-12-08 21:55 UTC)

<ide_opened_file>The user opened the file /Users/aaronengelmann/Desktop/bachelorarbeit_code/SALBP-2_Bachelorarbeit/salbp_2/src/salbp_2/experiment_runner.py in the IDE. This may or may not be related to the current task.</ide_opened_file>

warum ist seed unknown in random_solver ?

## Claude (2026-12-08 21:55 UTC)

_[used tool: Bash]_

## Claude (2026-12-08 21:55 UTC)

Im gespeicherten Stand sehe ich keinen Grund dafür. `seed` ist in [random_solver.py:34-37](random_solver.py#L34-L37) als Parameter deklariert, und der Aufruf in [experiment_runner.py:28](experiment_runner.py#L28) passt dazu. Pylance selbst habe ich nicht laufen lassen.

Mögliche Ursachen:
- **Die Meldung ist veraltet** oder eine Datei ist nicht gespeichert. Speichere alle Dateien und führe in VS Code "Developer: Reload Window" aus.
- **Die Meldung meint etwas anderes**, zum Beispiel eine andere Zeile oder "type is partially unknown".

Unabhängig davon sollte `seed` ein `int` sein, nicht `float`. Du übergibst `42`, und `random.Random(42)` und `random.Random(42.0)` sind zwar gleichwertig, aber `int` beschreibt besser, was du meinst:

```python
seed: int
```
Das betrifft `random_solver`, `run_experiment` und `config_class.py`.

Wenn die Meldung bleibt, schick mir bitte den genauen Text (mit der Maus über die markierte Stelle fahren) und die Zeile.
