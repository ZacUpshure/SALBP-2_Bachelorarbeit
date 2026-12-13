from statistics import mean
from typing import TypedDict


class Result(TypedDict):
    instance: str
    variant: str
    c: int


class InstanceRow(TypedDict):
    instance: str
    c_rpw: float
    c_random: float

# ist SA mit RPW besser als SA mit RND

# 1. mittlere taktzeit SA-RPW
# 2. mittlere taktzeit SA-RND
# 3. Untere Schranke 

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

# Was wir wissen möchten ist, auf wie vielen Instanzen, 
# RPW ->
#  -> Besser 
#  -> Gleich
#  -> Schlechter 
#  ist... Und wie groß ist der unterschied im Durchschnitt in Prozent ?.
 
def summary(rows: list[InstanceRow]) -> dict[str, float]:
    """anzahl besser/gleich/schlecht"""


