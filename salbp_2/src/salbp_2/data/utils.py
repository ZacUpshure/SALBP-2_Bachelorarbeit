
from collections import defaultdict

# convert tuple list into dictionary adjacancy list for successors
def convert_successors(precedence_list: list[tuple[int, int]]) -> defaultdict[int, list[int]]:
    succ: defaultdict[int, list[int]] = defaultdict(list)
    
    for i, j in precedence_list:
        succ[i].append(j)

    return succ

# convert tuple list into dictionary adjacancy list predecessors
def convert_predeccessor(precedence_list: list[tuple[int, int]]) -> defaultdict[int, list[int]]:
    pred: defaultdict[int, list[int]] = defaultdict(list)
    
    for i, j in precedence_list:
        pred[j].append(i)

    return pred

def create_tasks(task_times: dict[int, int]) -> list[int]:
    tasks: list[int] = list(task_times.keys())
    return tasks

# ### KI-GENERIERT -- Claude (Anthropic), 07.12.2026 ---start
# dict_to_list und is_valid: von Claude vorgeschlagen und so übernommen.
# Beleg: claude-export-2026-12-13, Chat "Check and validate im Experiment Runner".
# Siehe docs/KI_Nutzung.md.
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
# ### KI-GENERIERT ---end
