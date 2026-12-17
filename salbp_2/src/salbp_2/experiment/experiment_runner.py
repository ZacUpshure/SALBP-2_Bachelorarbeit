# ---------------------------------------------------------------------------
# TEILWEISE KI-GENERIERT: Ablauf der Schleife und Felder in results vom Autor.
# Von Claude (Anthropic) am 07.12.2026 übernommen (Chat "Check and validate im
# Experiment Runner", claude-export-2026-12-13):
#   - Typangabe dict[str, Any] und Rückgabe als {"config": ..., "results": ...}
#   - Fortschrittsanzeige mit tqdm (Import und Schleifenkopf)
#   - Aufruf von dict_to_list / is_valid im Block "Check and Validate"
#   - MIP-Block (auskommentiert)
# Siehe docs/KI_Nutzung.md.
# ---------------------------------------------------------------------------
from salbp_2.solvers.rpw_solver import rpw_solver
from salbp_2.data.utils import convert_predeccessor, convert_successors, is_valid, dict_to_list
from salbp_2.solvers.random_solver import random_solver
import random
# from mip_solver import solve_salbp2_mip, validate
from collections import defaultdict
from salbp_2.solvers.sa_solver import simulated_annealing, list_to_dict, objective
from salbp_2.data.instance_class import Instance
from typing import Any
from tqdm import tqdm

# config is an object that consists of T0, alpha, L, seed, time_budget

def run_experiment(all_instances: list[Instance], m: int, seed: int, time_budget: float) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    # for instance in all_instances:
    progress = tqdm(all_instances, desc="Experiment", unit="Instanz")  
    for instance in progress:
        progress.set_postfix_str(instance.name)  

        # Schritt 1: Zufall pro Instanz neu starten (jede Instanz einzeln nachrechenbar)
        # Schritt 2: RPW-Start und Zufallsstart bauen
        # ---Initial Solution---
        rng = random.Random(seed)
        prec = instance.precedence
        task_times = instance.task_time
        succ: defaultdict[int, list[int]] = convert_successors(prec)
        pred: defaultdict[int, list[int]] = convert_predeccessor(prec)
        c_rpw, a_rpw = rpw_solver(instance, m)
        c_random, a_random = random_solver(pred, task_times, m, seed)

        # Schritt 3: SA einmal auf jeden Start laufen lassen.
        # Achtung: beide SA-Läufe teilen sich denselben rng.
        # ---SA---
        rpw_sol: dict[int, int] = list_to_dict(a_rpw)
        rand_sol: dict[int, int] = list_to_dict(a_random)

        rpw_sa = simulated_annealing(rpw_sol, 
                                     objective=lambda sol: objective(sol, task_times),
                                     pred=pred, 
                                     succ=succ,
                                     m=m,
                                     rng=rng
        )
        random_sa = simulated_annealing(rand_sol, 
                                        objective=lambda sol: objective(sol, task_times),
                                        pred=pred, 
                                        succ=succ,
                                        m=m,
                                        rng=rng
        )
        # ---Exact reference---

        # res_mip = solve_salbp2_mip(
        #     instance,
        #     m,
        #     time_budget,
        #     upper_bound=c_rpw,      # RPW-Taktzeit als obere Schranke
        # )

        # Schritt 4: Beide Ergebnisse prüfen (is_valid). Ist eins falsch, stoppt alles.
        # Schritt 5: Beide Ergebnisse speichern (Start-c, End-c, Verteilung).
        # ---Check and Validate---

        # SA_RPW
        a_rpw_sa, c_rpw_sa = rpw_sa

        assignment: list[list[int]] = dict_to_list(a_rpw_sa, m)
        if not is_valid(assignment, c_rpw_sa , task_times, prec, m):
            raise ValueError(f"Ungültige Lösung: {instance.name}, SA-RPW")

        results.append({
           "instance": instance.name,
           "variant": "SA-RPW",
           "initial_solution_c": c_rpw,
           "initial_solution_a": a_rpw,
           "c": c_rpw_sa,
           "assignment": assignment,
        })

        # SA_RANDOM
        a_random_sa, c_random_sa = random_sa

        assignment = dict_to_list(a_random_sa, m)
        if not is_valid(assignment, c_random_sa, task_times, prec, m):
            raise ValueError(f"Ungültige Lösung: {instance.name}, SA-Zufall")

        results.append({
           "instance": instance.name,
           "variant": "SA-Zufall",
           "initial_solution_c": c_random,
           "initial_solution_a": a_random,
           "c": c_random_sa,
           "assignment": assignment,
        })

        # MIP
        # Ohne Lösung (z. B. Zeitlimit) sind c und assignment None -> kein Fehler

        # if res_mip.assignment is not None and not validate(res_mip, instance, m):
        #     raise ValueError(f"Ungültige Lösung: {instance.name}, MIP")

        # results.append({
        #    "instance": instance.name,
        #    "variant": "MIP",
        #    "c": res_mip.c,
        #    "assignment": res_mip.assignment,
        #    "status": res_mip.status,
        #    "gap": res_mip.gap,
        #    "runtime": res_mip.runtime,
        # })

    # Am Ende: Einstellungen einmal oben, darunter alle Ergebnisse.
    return {
        "config": {
            "m": m,
            "seed": seed,
            "time_budget": time_budget,
        },
        "results": results,
    }

