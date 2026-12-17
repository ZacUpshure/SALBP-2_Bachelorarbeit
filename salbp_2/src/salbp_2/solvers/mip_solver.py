# ---------------------------------------------------------------------------
# KI-GENERIERT: vollständige Datei von Claude (Anthropic) erstellt.
# Wird im Experiment nicht verwendet (Aufruf im Runner auskommentiert); mit der
# Betreuerin abgesprochen, da das MIP nicht zum Hauptthema gehört. Als
# Vergleichswert dient stattdessen die untere Schranke LC (lower_bound).
# Spätere Anpassungen durch Claude (Belege in claude-export-2026-12-13):
#   - 28.11.2026: Zeitlimit-Fehler behoben (SetTimeLimit mindestens 1 ms),
#     Installation von OR-Tools (Chat "Übersicht bestehender Codebase")
#   - 07.12.2026: Typangaben und pyright-Kommentare, Umstellung auf die
#     Instance-Klasse, Rückgabe als Stationslisten, validate
#     (Chat "mip_solver.py Fehler beheben")
# Siehe docs/KI_Nutzung.md.
# ---------------------------------------------------------------------------
# OR-Tools liefert für pywraplp keine Typinformationen; die folgenden Pylance-Meldungen
# stammen daher aus der Bibliothek und werden nur für diese Datei abgeschaltet.
# pyright: reportMissingTypeStubs=false, reportAttributeAccessIssue=false
# pyright: reportUnknownMemberType=false, reportUnknownVariableType=false, reportUnknownArgumentType=false
"""
SALBP-2 als MIP mit Google OR-Tools (pywraplp, Backend SCIP / Fallback CBC).

Gegeben: Stationsanzahl m, Tasks V, Taskzeiten t, Vorrangbeziehungen (i, j) = "i vor j".
Gesucht: minimale Taktzeit c.

Modell (Stationsbasiert, x_ik = 1 <=> Task i liegt auf Station k):
    min  c
    s.t. sum_{k in [E_i, L_i]} x_ik = 1                        für alle i      (jede Task genau einmal)
         sum_i t_i * x_ik <= c                                   für alle k      (Stationslast <= Takt)
         sum_k k * x_ik <= sum_k k * x_jk                        für alle (i,j)  (Vorrang)
         x_ik in {0,1},  LB <= c <= UB

Preprocessing: Mit einer oberen Schranke UB für c (z. B. aus SA oder RPW) werden für jede Task
früheste/späteste Stationen E_i, L_i berechnet; Variablen außerhalb dieses Fensters entfallen.
Je enger UB, desto kleiner und schneller das Modell.

Installation:  pip install ortools
"""

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field
from typing import Any

from ortools.linear_solver import pywraplp

from salbp_2.data.instance_class import Instance


@dataclass
class MIPResult:
    c: int | None                        # beste gefundene Taktzeit (None, wenn keine Lösung)
    assignment: list[list[int]] | None   # Task-IDs je Station (gleiches Format wie rpw_solver)
    station_loads: list[int] | None      # Summe der Taskzeiten je Station
    status: str                          # OPTIMAL | FEASIBLE (Zeitlimit, nicht bewiesen) | INFEASIBLE | NO_SOLUTION | ...
    lower_bound: float | None = None     # beste duale Schranke des Solvers
    gap: float | None = None             # (c - LB) / c
    runtime: float = 0.0                 # Sekunden (inkl. Modellaufbau)
    solver_name: str = ""
    extra: dict[str, Any] = field(default_factory=dict[str, Any])


_STATUS: dict[int, str] = {
    pywraplp.Solver.OPTIMAL: "OPTIMAL",
    pywraplp.Solver.FEASIBLE: "FEASIBLE",
    pywraplp.Solver.INFEASIBLE: "INFEASIBLE",
    pywraplp.Solver.UNBOUNDED: "UNBOUNDED",
    pywraplp.Solver.ABNORMAL: "ABNORMAL",
    pywraplp.Solver.NOT_SOLVED: "NO_SOLUTION",
}


def _transitive_closure(n: int, prec_idx: list[tuple[int, int]]) -> tuple[list[set[int]], list[set[int]]]:
    """Alle (auch indirekten) Vorgänger und Nachfolger je Task (Index-basiert)."""
    succ: list[set[int]] = [set() for _ in range(n)]
    pred: list[set[int]] = [set() for _ in range(n)]
    for i, j in prec_idx:
        succ[i].add(j)
        pred[j].add(i)

    def reach(adj: list[set[int]]) -> list[set[int]]:
        out: list[set[int]] = []
        for s in range(n):
            seen: set[int] = set()
            stack = list(adj[s])
            while stack:
                v = stack.pop()
                if v not in seen:
                    seen.add(v)
                    stack.extend(adj[v])
            out.append(seen)
        return out

    return reach(pred), reach(succ)


def solve_salbp2_mip(
    instance: Instance,
    m: int,
    time_budget: float,
    upper_bound: int | None = None,
    solver_name: str = "SCIP",
    num_threads: int | None = None,
    verbose: bool = False,
) -> MIPResult:
    """
    Löst SALBP-2 als MIP.

    instance     : Instanz mit task_time {task: t} und precedence [(i, j)] = "i vor j"
    m            : Anzahl Stationen
    time_budget  : Zeitlimit in Sekunden
    upper_bound  : optional bekannte Taktzeit (z. B. aus SA/RPW) -> engere Stationsfenster
    solver_name  : "SCIP" (Standard), "CBC" oder ein anderes von OR-Tools unterstütztes MIP-Backend
    """
    t_start = time.perf_counter()

    tasks = sorted(instance.task_time)
    n = len(tasks)
    idx = {task: i for i, task in enumerate(tasks)}
    t = [instance.task_time[task] for task in tasks]
    prec_idx = [(idx[a], idx[b]) for a, b in instance.precedence]

    # ---- Schranken für c --------------------------------------------------
    total = sum(t)
    lb = max(max(t), math.ceil(total / m))
    ub = total if upper_bound is None else min(upper_bound, total)
    if ub < lb:
        raise ValueError(f"upper_bound {ub} liegt unter der trivialen unteren Schranke {lb}")

    # ---- Stationsfenster E_i, L_i (1-basiert) -----------------------------
    preds, succs = _transitive_closure(n, prec_idx)
    E = [max(1, math.ceil((t[i] + sum(t[p] for p in preds[i])) / ub)) for i in range(n)]
    L = [min(m, m + 1 - math.ceil((t[i] + sum(t[s] for s in succs[i])) / ub)) for i in range(n)]
    if any(E[i] > L[i] for i in range(n)):
        return MIPResult(None, None, None, "INFEASIBLE", runtime=time.perf_counter() - t_start,
                         solver_name=solver_name, extra={"reason": "leeres Stationsfenster bei gegebenem UB"})

    # ---- Solver -----------------------------------------------------------
    solver = pywraplp.Solver.CreateSolver(solver_name)
    if solver is None:
        solver_name = "CBC"
        solver = pywraplp.Solver.CreateSolver("CBC")
    if solver is None:
        raise RuntimeError("Kein MIP-Backend in OR-Tools verfügbar (SCIP/CBC).")
    if verbose:
        solver.EnableOutput()
    if num_threads:
        solver.SetNumThreads(num_threads)

    # ---- Variablen --------------------------------------------------------
    x = {(i, k): solver.BoolVar(f"x_{i}_{k}") for i in range(n) for k in range(E[i], L[i] + 1)}
    c = solver.IntVar(lb, ub, "c")

    # ---- Nebenbedingungen -------------------------------------------------
    for i in range(n):
        solver.Add(sum(x[i, k] for k in range(E[i], L[i] + 1)) == 1)

    for k in range(1, m + 1):
        terms = [t[i] * x[i, k] for i in range(n) if (i, k) in x]
        if terms:
            solver.Add(sum(terms) <= c)

    def station(i: int) -> Any:
        return sum(k * x[i, k] for k in range(E[i], L[i] + 1))

    for i, j in prec_idx:
        solver.Add(station(i) <= station(j))

    solver.Minimize(c)

    # ---- Lösen ------------------------------------------------------------
    remaining = max(0.0, time_budget - (time.perf_counter() - t_start))
    solver.SetTimeLimit(max(1, int(remaining * 1000)))  # 0 würde "ohne Limit" bedeuten
    status = solver.Solve()
    status_str = _STATUS.get(status, str(status))
    runtime = time.perf_counter() - t_start

    if status not in (pywraplp.Solver.OPTIMAL, pywraplp.Solver.FEASIBLE):
        return MIPResult(None, None, None, status_str, runtime=runtime, solver_name=solver_name)

    # ---- Ergebnis auslesen ------------------------------------------------
    stations: list[list[int]] = [[] for _ in range(m)]
    for (i, k), var in x.items():
        if var.solution_value() > 0.5:
            stations[k - 1].append(tasks[i])
    loads = [sum(instance.task_time[task] for task in station_tasks) for station_tasks in stations]
    c_val = max(loads)  # tatsächliche Taktzeit der Zuordnung (robust gegen Rundung)
    best_bound = solver.Objective().BestBound()
    gap = (c_val - best_bound) / c_val if c_val else 0.0

    return MIPResult(
        c=c_val,
        assignment=stations,
        station_loads=loads,
        status=status_str,
        lower_bound=best_bound,
        gap=max(0.0, gap),
        runtime=runtime,
        solver_name=solver_name,
        extra={"n_vars": solver.NumVariables(), "n_constraints": solver.NumConstraints(),
               "trivial_lb": lb, "ub_used": ub},
    )


def validate(result: MIPResult, instance: Instance, m: int) -> bool:
    """Prüft Zuordnung: m Stationen, jede Task genau einmal, Vorrang eingehalten."""
    if result.assignment is None or len(result.assignment) != m:
        return False
    assigned = [task for station_tasks in result.assignment for task in station_tasks]
    if sorted(assigned) != sorted(instance.task_time):
        return False
    station_of = {task: k for k, station_tasks in enumerate(result.assignment) for task in station_tasks}
    return all(station_of[a] <= station_of[b] for a, b in instance.precedence)
