from statistics import mean
from typing import TypedDict


# ### KI-GENERIERT -- Claude (Anthropic), 13.12.2026 ---start
# Typdefinitionen Result und InstanceRow (Behebung von Pylance-Meldungen).
# Beleg: claude-export-2026-12-13, Chat "Pylance-Typen in evaluation_job.py".
# Die Funktionen per_instance, lower_bound und summary schrieb der Autor
# (KI als Tutor), siehe docs/KI_Nutzung.md.
class Result(TypedDict):
    instance: str
    variant: str
    c: int


class InstanceRow(TypedDict):
    instance: str
    c_rpw: float
    c_random: float
# ### KI-GENERIERT ---end

# ist SA mit RPW besser als SA mit RND

# 1. mittlere taktzeit SA-RPW
# 2. mittlere taktzeit SA-RND
# 3. Untere Schranke 

# Was wir wissen möchten ist, auf wie vielen Instanzen, 
# RPW ->
#  -> Besser 
#  -> Gleich
#  -> Schlechter 
#  ist... Und wie groß ist der unterschied im Durchschnitt in Prozent ?.

# Lern-Kommentare "Schritt 1, 2, ..." passen zur Übersicht (Abschnitt "Evaluation Job").

# Schritt 1: Pro Instanz beide Ergebnisse nebeneinander stellen
# (c mit RPW-Start und c mit Zufallsstart).
def per_instance(results: list[Result]) -> list[InstanceRow]:
    """mittlere taktzeit SA-RPW, SA-RND"""
    werte: dict[tuple[str, str], list[int]] = {}

    for result in results:
        key  = (result["instance"], result["variant"])
        werte.setdefault(key, []).append(result["c"])

    # Instanznamen aus den Schlüsseln holen.
    # Name ist das Element an Position 0
    # Namen ohne duplikate sammeln und sortieren
    names: list[str] = sorted({key[0] for key in werte})

    rows: list[InstanceRow] = []
    for name in names:
        rows.append({
            "instance": name,
            "c_rpw":    mean(werte[(name, "SA-RPW")]),   # Mittelwert von werte[(name, "SA-RPW")]
            "c_random": mean(werte[(name, "SA-Zufall")]),   # Mittelwert von werte[(name, "SA-Zufall")]
        })
    return rows

# Schritt 3: LC ausrechnen, genau wie im RPW. (Wird noch nirgends aufgerufen.)
def lower_bound(task_times: dict[int, int], m: int) -> int:
    """LC für die Taktzeit nach Ritt & Costa (2018)"""
    longest_task = max(task_times.values())
    workload_bound = -(-sum(task_times.values()) // m)

    return max(longest_task, workload_bound)
 
# Schritt 2: Wie viel Prozent ist RPW besser? Dann zählen: besser, gleich, schlechter.
# Formel: (c_zufall - c_rpw) / c_zufall * 100
# Beispiel: c_zufall = 1100, c_rpw = 1045 -> 5 % besser.
def summary(rows: list[InstanceRow]) -> dict[str, float]:
    """anzahl besser/gleich/schlecht"""
    better = 0
    equal = 0
    worse = 0
    diffs: list[float] = []

    for row in rows:
        c_rpw = row["c_rpw"]
        c_random = row["c_random"]
        # 1. diff ausrechnen und an diffs anhängen
        diff = (c_random - c_rpw) / c_random * 100
        diffs.append(diff)
        # 2. passenden Zähler erhöhen
        if c_rpw < c_random:          # RPW hat die kleinere Taktzeit
            better += 1
        elif c_rpw == c_random:        # beide gleich
            equal += 1
        else:
            worse += 1

    mean_diff_percent = mean(diffs)

    return {
        "rpw_better": better,
        "rpw_worse": worse,
        "equal": equal,
        "mean_diff_percent": mean_diff_percent,   # Mittelwert von diffs
    }


