# import math
import random
# import time
from collections import defaultdict
import math
from typing import Callable
# from instance_class import Instance
# from utils import convert_successors

# https://www.geeksforgeeks.org/dsa/implement-simulated-annealing-in-python/

# KI-FEHLERBEHEBUNG -- Claude Sonnet 5.5 (Anthropic), 01.12.2026. KI: K14
# In einer früheren Fassung dieser Datei hat Claude auf Anfrage des Autors vier
# Fehler direkt behoben: fehlendes "import time", Schleife über .items() in
# objective, rng als Parameter der Nachbarfunktion, Übergabe der Nachfolger
# (statt der Paarliste) an is_feasible. Die Datei wurde danach vom Autor
# überarbeitet (KI als Tutor, KI: K07). Davon erhalten sind .items() in objective
# und die Übergabe von succ an is_feasible. Siehe docs/KI_Nutzung.md.


# Lern-Kommentare "Schritt 1, 2, ..." passen zur Übersicht (Abschnitt "SA Solver").

# Umwandlung: Liste von Stationen -> Dictionary Task -> Station.
def list_to_dict(assignment: list[list[int]]) -> dict[int, int]:
    solution: dict[int, int] = { task: station for station, tasks in enumerate(assignment) for task in tasks }
    return solution

# Schritt 1: Lösung bewerten.
# Last jeder Station ausrechnen. Die größte Last ist c.
def objective(solution: dict[int, int], tasktimes: dict[int, int] ):
    station_loads: defaultdict[int, int] = defaultdict(int)
    for task, station in solution.items():         # KI: K14 (Fehlerbehebung)
        station_loads[station] += tasktimes[task] 

    max_time = max(station_loads.values())
    return max_time

# Teil von Schritt 2: Wohin darf Task j?
# lo = höchste Station seiner Vorgänger (davor darf er nicht).
# hi = niedrigste Station seiner Nachfolger (dahinter darf er nicht).
# Beispiel: Vorgänger auf 1 und 2, Nachfolger auf 5 und 6 -> erlaubt 2 bis 5.
def bounds(j: int, 
           solution: dict[int, int], 
           pred: defaultdict[int, list[int]], 
           succ: defaultdict[int, list[int]], 
           m: int) -> tuple[int, int]:
    lo: int = max((solution[p] for p in pred[j]), default=0)
    hi: int = min((solution[s] for s in succ[j]), default=m - 1)
    return lo, hi

# Schritt 2: Einen Nachbarn bauen.
# Zufälligen Task wählen, erlaubten Bereich ausrechnen, eine andere Station
# daraus wählen. Hat der Task keine andere Station: nächsten Task probieren.
def shift_neighbor(solution: dict[int, int], 
                   pred: defaultdict[int, list[int]],
                   succ: defaultdict[int, list[int]], 
                   m: int, 
                   rng: random.Random, 
                   max_tries: int =100) -> dict[int, int] | None:
    # sorted: damit der Zufall bei gleichem Seed immer denselben Task trifft
    tasks: list[int] = sorted(solution)
    for _ in range(max_tries):
        j = rng.choice(tasks)                             # zufälligen Task wählen
        lo, hi = bounds(j, solution, pred, succ, m)       # Bereich mit bounds berechnen
        moeglich = [s for s in range(lo, hi + 1) if s != solution[j]]  # Stationen ohne die aktuelle
        if moeglich:
            neu = solution.copy()                # Kopie der Lösung
            neu[j] = rng.choice(moeglich)        # zufällige Station aus moeglich
            return neu
    
    return None

# Prüfung am Start: Stimmen alle Vorränge der Startlösung?
def is_feasible(solution: dict[int, int],
                succ: defaultdict[int, list[int]]) -> bool:
    for i in solution:
        for s in succ[i]:
            if solution[i] > solution[s]:              # Vorrang verletzt?
                return False
    return True

def simulated_annealing(
    start: dict[int, int],
    objective: Callable[[dict[int, int]], float],
    pred: defaultdict[int, list[int]],
    succ: defaultdict[int, list[int]],
    m: int,
    rng: random.Random,
    initial_temp: float = 100.0,
    cooling_rate: float = 0.95,
    min_temp: float = 1e-3,
    iterations_per_temp: int = 100,
) -> tuple[dict[int, int], float]:
    if initial_temp <= min_temp or min_temp <= 0:
        raise ValueError("Initial temperature must exceed minimum temperature.")
    if not 0 < cooling_rate < 1:
        raise ValueError("Cooling rate must be between 0 and 1.")
    if iterations_per_temp < 1:
        raise ValueError("Iterations per temperature must be positive.")
    if not is_feasible(start, succ):
        raise ValueError("Start solution is not feasible.")

    current = start.copy()
    current_score = objective(current)

    # Schritt 5 (Teil 1): Die beste Lösung wird getrennt gemerkt.
    best = current.copy()
    best_score = current_score

    temperature = initial_temp

    while temperature > min_temp:
        for _ in range(iterations_per_temp):
            # Schritt 2: Nachbarn bauen und mit Schritt 1 bewerten
            candidate = shift_neighbor(current, pred, succ, m, rng)
            if candidate is None:
                continue
            candidate_score = objective(candidate)

            # Schritt 3: Annehmen oder nicht.
            # delta <= 0 (gleich oder besser): immer annehmen.
            # delta > 0 (schlechter): nur manchmal, je höher T, desto öfter.
            delta = candidate_score - current_score

            if delta <= 0 or rng.random() < math.exp(-delta / temperature):
                current = candidate
                current_score = candidate_score

                # Schritt 5 (Teil 2): neue beste Lösung merken
                if current_score < best_score:
                    best = current.copy()
                    best_score = current_score

        # Schritt 4: Abkühlen. Nach 100 Versuchen T mal 0,95.
        # Ende, wenn T unter min_temp fällt. Ergibt rund 225 Stufen,
        # also rund 22.500 Schritte. Das Zeitbudget wird hier nicht benutzt.
        temperature *= cooling_rate

    return best, best_score

