# import math
import random
# import time
from collections import defaultdict
import math
from typing import Callable
# from instance_class import Instance
# from utils import convert_successors

# https://www.geeksforgeeks.org/dsa/implement-simulated-annealing-in-python/


def list_to_dict(assignment: list[list[int]]) -> dict[int, int]:
    solution: dict[int, int] = { task: station for station, tasks in enumerate(assignment) for task in tasks }
    return solution

def objective(solution: dict[int, int], tasktimes: dict[int, int] ):
    station_loads: defaultdict[int, int] = defaultdict(int)
    for task, station in solution.items():
        station_loads[station] += tasktimes[task] 

    max_time = max(station_loads.values())
    return max_time

def bounds(j: int, 
           solution: dict[int, int], 
           pred: defaultdict[int, list[int]], 
           succ: defaultdict[int, list[int]], 
           m: int) -> tuple[int, int]:
    lo: int = max((solution[p] for p in pred[j]), default=0)
    hi: int = min((solution[s] for s in succ[j]), default=m - 1)
    return lo, hi

def shift_neighbor(solution: dict[int, int], 
                   pred: defaultdict[int, list[int]],
                   succ: defaultdict[int, list[int]], 
                   m: int, 
                   rng: random.Random, 
                   max_tries: int =100) -> dict[int, int] | None:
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

    best = current.copy()
    best_score = current_score

    temperature = initial_temp

    while temperature > min_temp:
        for _ in range(iterations_per_temp):
            candidate = shift_neighbor(current, pred, succ, m, rng)
            if candidate is None:
                continue
            candidate_score = objective(candidate)

            delta = candidate_score - current_score

            if delta <= 0 or rng.random() < math.exp(-delta / temperature):
                current = candidate
                current_score = candidate_score

                if current_score < best_score:
                    best = current.copy()
                    best_score = current_score

        temperature *= cooling_rate

    return best, best_score

