# ---------------------------------------------------------------------------
# KI-GESTÜTZT: Gerüst mit Lücken (Kommentare "TODO 1-3" und "C-F") von Claude
# (Anthropic) am 07.12.2026 vorgegeben; die Lücken hat der Autor selbst gefüllt.
# Entscheidung für zufällige Stationen (Variante B) durch den Autor.
# Beleg: claude-export-2026-12-13, Chat "mip_solver.py Fehler beheben".
# Siehe docs/KI_Nutzung.md.
# ---------------------------------------------------------------------------
import random
from collections import defaultdict
from salbp_2.solvers.sa_solver import objective
from salbp_2.data.utils import create_tasks


def random_order(tasks: list[int], pred: defaultdict[int, list[int]],
                 rng: random.Random) -> list[int]:
    order: list[int] = []
    done: set[int] = set()

    while len(order) < len(tasks):
        available = [t for t in tasks if t not in done and all(p in done for p in pred[t])]   # TODO 1
        j = rng.choice(available)           # TODO 2
        order.append(j)                     # TODO 3: j merken
        done.add(j)
        

    return order


def assign_random_stations(order: list[int], 
                           pred: defaultdict[int, list[int]],
                           m: int, 
                           rng: random.Random) -> dict[int, int]:
    solution: dict[int, int] = {}
    for j in order:
        lo = max((solution[p] for p in pred[j]), default=0)      # aus den Vorgängern
        hi = m - 1                                               # aus den Nachfolgern
        solution[j] = rng.randint(lo, hi)

    return solution

def random_solver(pred: defaultdict[int, list[int]],
                  task_times: dict[int, int],
                  m: int, 
                  seed: float) -> tuple[int, list[list[int]]]:
    rng = random.Random(seed)
    tasks: list[int] = create_tasks(task_times)
    order = random_order(tasks, pred, rng)     # C
    solution = assign_random_stations(order, pred, m, rng)  # D

    stations: list[list[int]] = [[] for _ in range(m)]

    for i in order:
        stations[solution[i]].append(i)
    # E: jeden Task in die Liste seiner Station einfügen

    c = objective(solution, task_times)         # F
    return c, stations