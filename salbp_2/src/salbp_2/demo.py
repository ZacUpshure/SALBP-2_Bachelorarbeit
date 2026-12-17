from pathlib import Path
from salbp_2.data.parser import parse_folder
from salbp_2.data.utils import convert_successors, convert_predeccessor
from salbp_2.solvers.random_solver import random_solver
import random
from salbp_2.solvers.rpw_solver import rpw_solver
from collections import defaultdict
from salbp_2.solvers.sa_solver import is_feasible, list_to_dict, shift_neighbor, objective, simulated_annealing 

# from mip_solver import solve_salbp2_mip, validate

data_dir = Path("/Users/aaronengelmann/Desktop/bachelorarbeit_code/data")

all_instances = parse_folder(data_dir)

# print(f"{len(all_instances)} Instanzen geladen.\n")

# for inst in all_instances:
#     print(f"Geladen: {inst.name} | Precedences: {len(inst.precedence)}")

instance = all_instances[0]

m: int = 7
c, assignments = rpw_solver(instance, m)
# print(instance.task_time)
print(f"result of rpw solver:  cycletime {c}s for assignments of tasks to stations {assignments} with {m} stations")



test_sol: dict[int, int] = list_to_dict(assignments)

prec = instance.precedence
succ: defaultdict[int, list[int]] = convert_successors(prec)
pred: defaultdict[int, list[int]] = convert_predeccessor(prec)
print("predecessors: ", pred)
################ shift neighbor test ####################

rng = random.Random(42)
vorher = test_sol.copy()
for _ in range(1000):
    neu = shift_neighbor(test_sol, pred, succ, m, rng)
    assert neu is not None
    assert is_feasible(neu, succ)
    count: int = 0
    for t in neu:
        if neu[t] != test_sol[t]:
            count += 1 
    geaendert = count
    assert geaendert == 1

assert test_sol == vorher      # alte Lösung unverändert
print("alle 1000 Tests bestanden")

################ MIP solver test ####################
# KI-GENERIERT: MIP-Teil dieses Beispiels von Claude (Anthropic) am 07.12.2026
# vervollständigt (Chat "mip_solver.py Fehler beheben"). Siehe docs/KI_Nutzung.md.
# time_budget: float = 100

# res = solve_salbp2_mip(
#     instance,
#     m,
#     time_budget,
#     upper_bound=c,      # RPW-Taktzeit als obere Schranke
# )
# print(f"result of mip solver:  cycletime {res.c}s, status {res.status}, station loads {res.station_loads}, gap {res.gap}")
# print(f"assignments of tasks to stations {res.assignment}")
# assert validate(res, instance, m)


################ SA solver test ####################
rng = random.Random(42)
best, best_score = simulated_annealing(
    start=test_sol,
    objective=lambda sol: objective(sol, instance.task_time),   # hier deine objective-Funktion einsetzen
    pred=pred, succ=succ, m=m, rng=rng,
)
print(best_score, is_feasible(best, succ))

################ random solver test ####################

test_rand: tuple[int, list[list[int]]] = random_solver(pred, instance.task_time, m, seed=42)
print("random solution: ", test_rand)









# succ_of_17: list[int] = []
# for i,j in prec:
#   if i == 17: 
#     succ_of_17.append(j)

# tasktimes = instance.task_time

# succ = convert_successors(prec)
# pred = convert_predeccessor(prec)
# succ_rpw = rpw_all(instance.task_time, succ)
# sorted_by_positional_weight = custom_sort(succ_rpw)

# print("successor list: ", succ)
# print("tasktime: ", instance.task_time)
# print("succ rpw: ", succ_rpw)
# print("sorted succ rpw: ", sorted_by_positional_weight)

# task_assignment(sorted_by_positional_weight, tasktimes, c=300)
# task_assignment_c(sorted_by_positional_weight, tasktimes, pred, c=300)
