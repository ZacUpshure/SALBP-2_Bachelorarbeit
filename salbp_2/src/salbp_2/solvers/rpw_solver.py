from collections import defaultdict
from salbp_2.data.utils import convert_predeccessor, convert_successors
from salbp_2.data.instance_class import Instance

# Lern-Kommentare "Schritt 1, 2, ..." passen zur Übersicht (Abschnitt "RPW Solver").

# Schritt 1: Gewicht pro Task.
# Gewicht = eigene Zeit + Zeit aller Tasks, die danach kommen müssen (auch indirekt).
# iterative_dfs sammelt diese Nachfolger. Das set zählt jeden nur einmal.
#https://www.datacamp.com/tutorial/depth-first-search-in-python
def iterative_dfs(precedence_list: defaultdict[int, list[int]], start: int) -> set[int]:
    gefunden: set[int] = set()  # Track visited nodes
    offen: list[int] = [start]  # Stack for DFS

    while offen:                        # Continue until stack is empty
        aktuell = offen.pop()           # Pop a node from the stack
        for j in precedence_list[aktuell]:
            if j not in gefunden:       
                gefunden.add(j)         # Mark node as visited
                offen.append(j)         # add node to stack

    return gefunden

def rpw(task: int, tasktimes: dict[int, int], adj: defaultdict[int, list[int]]) -> int:
    nachfolger = iterative_dfs(adj, task)
    gesamtzeit = tasktimes[task] 
    for t in nachfolger:
        gesamtzeit = gesamtzeit + tasktimes[t]
    return gesamtzeit

def rpw_all(tasktimes: dict[int, int], adj: defaultdict[int, list[int]]) -> dict[int, int]:
    ergebnis: dict[int, int] = {}
    for task in tasktimes:                          
        ergebnis[task] = rpw(task, tasktimes, adj)
    return ergebnis


# Schritt 2: Rangliste.
# Größtes Gewicht zuerst. Bei Gleichstand die kleinere Task-Nummer zuerst.
def custom_sort(tasks: dict[int, int]) -> list[tuple[int, int]]:
    # https://www.geeksforgeeks.org/python/python-custom-sorting-in-list-of-tuples/
    my_list: list[tuple[int, int]] = list(tasks.items())
    my_list.sort(key=lambda x: (-x[1], x[0]))
    # ergebnis: dict[int, int] = dict(my_list)
    return my_list

# Schritt 3: Verteilen für ein festes c.
# Immer nur eine Station offen. Nimm den ersten Task der Rangliste, der noch
# passt und dessen Vorgänger schon verteilt sind. Passt keiner: nächste Station.
# ### KI-GENERIERT -- Claude Sonnet 5.5 (Anthropic), 29.11.2026 ---start
# task_assignment_c: Vom Autor entworfene erste Version von Claude überarbeitet
# und so übernommen. Beleg: ki_quellen/coding_sessions/code_1.md (Ausarbeitung).
# Siehe docs/KI_Nutzung.md.
def task_assignment_c(
    priority_list: list[tuple[int, int]],
    tasktimes: dict[int, int],
    predecessors: dict[int, list[int]],   
    c: int,
) -> list[list[int]]:
    unassigned = [t for t, _ in priority_list]   # bleibt in prioritätsreihenfolge
    assigned: set[int] = set()
    stations: list[list[int]] = []

    while unassigned:
        station: list[int] = []
        load = 0

        while True:
            for t in unassigned:                  # immer wieder von vorn
                fits = load + tasktimes[t] <= c
                available = all(p in assigned for p in predecessors[t])
                if fits and available:
                    station.append(t)
                    assigned.add(t)
                    unassigned.remove(t)
                    load += tasktimes[t]
                    break                         # suche wieder oben beginnen
            else:                                 # for-Schleife ohne break: nichts passt mehr
                break

        if not station:                           # schutz gegen endlosschleife
            raise ValueError(f"Keine Aufgabe zuordenbar (t_max > c?): {unassigned}")

        stations.append(station)
        # print(f"Station {len(stations)}: {station}, Auslastung {load}/{c}")

    return stations
# ### KI-GENERIERT ---end

# Schritt 4: c suchen.
# Starte bei c = LC. Reichen m Stationen? Dann fertig. Sonst c + 1.
# Höchstens bis UC = 2 * LC.
def solve_salbp2(m: int,
                priority_list: list[tuple[int, int]],
                tasktimes: dict[int, int],
                predecessors: dict[int, list[int]]
                ): 
    lc = max(max(tasktimes.values()), -(-sum(tasktimes.values()) // m))
    uc = 2*lc

    for c in range(lc, uc+1):
        result: list[list[int]] = task_assignment_c(priority_list, tasktimes, predecessors, c)

        if len(result) <= m: 
            return c, result

    raise Exception("Es gibt keine lösung in [lc, uc]")

def rpw_solver(instance: Instance, m: int):
    prec: list[tuple[int, int]] = instance.precedence
    tasktimes: dict[int, int] = instance.task_time
    succ: defaultdict[int, list[int]] = convert_successors(prec)
    pred: defaultdict[int, list[int]] = convert_predeccessor(prec)
    succ_rpw: dict[int, int] = rpw_all(instance.task_time, succ)
    sorted_by_positional_weight: list[tuple[int, int]] = custom_sort(succ_rpw)
    # stations: list[list[int]] = task_assignment_c(sorted_by_positional_weight, tasktimes, pred, c=300)
    result: tuple[int, list[list[int]]] = solve_salbp2(m, sorted_by_positional_weight, tasktimes, pred)
    return result