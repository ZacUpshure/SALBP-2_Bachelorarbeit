import math
from statistics import mean, median
from typing import Any


def reference_c(mip: dict[str, Any] | None) -> tuple[int | None, bool]:
    """Referenzwert und ob er bewiesen optimal ist."""
    if mip is None:
        return None, False
    if mip.get("status") == "OPTIMAL":
        return mip["c"], True
    lower_bound = mip.get("lower_bound")
    if lower_bound is None:
        return None, False
    return math.ceil(lower_bound - 1e-6), False


def deviation(c: float, c_ref: int | None) -> float | None:
    return None if c_ref is None else (c - c_ref) / c_ref


def evaluate(experiment: dict[str, Any]) -> list[dict[str, Any]]:
    """Eine Zeile pro Instanz mit allen Kennzahlen."""
    # Einträge nach Instanz und Variante gruppieren
    by_instance: dict[str, dict[str, dict[str, Any]]] = {}
    for entry in experiment["results"]:
        by_instance.setdefault(entry["instance"], {})[entry["variant"]] = entry

    rows: list[dict[str, Any]] = []
    for name, variants in by_instance.items():
        rpw = variants["SA-RPW"]
        rand = variants["SA-Zufall"]
        c_ref, optimal = reference_c(variants.get("MIP"))

        rows.append({
            "instance": name,
            "m": experiment["config"]["m"],
            "seed": experiment["config"]["seed"],
            "c_rpw_start": rpw["initial_solution_c"],
            "c_random_start": rand["initial_solution_c"],
            "c_sa_rpw": rpw["c"],
            "c_sa_random": rand["c"],
            # positiv = SA-RPW ist besser
            "rel_diff": (rand["c"] - rpw["c"]) / rand["c"],
            "improvement_rpw": (rpw["initial_solution_c"] - rpw["c"]) / rpw["initial_solution_c"],
            "improvement_random": (rand["initial_solution_c"] - rand["c"]) / rand["initial_solution_c"],
            "c_ref": c_ref,
            "ref_is_optimal": optimal,
            "dev_rpw_start": deviation(rpw["initial_solution_c"], c_ref),
            "dev_sa_rpw": deviation(rpw["c"], c_ref),
            "dev_sa_random": deviation(rand["c"], c_ref),
        })
    return rows


def summarize(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Kennzahlen über alle Zeilen."""
    diffs = [row["rel_diff"] for row in rows]
    summary: dict[str, Any] = {
        "n_instances": len(rows),
        "rpw_better": sum(d > 0 for d in diffs),
        "equal": sum(d == 0 for d in diffs),
        "rpw_worse": sum(d < 0 for d in diffs),
        "mean_rel_diff": mean(diffs),
        "median_rel_diff": median(diffs),
    }
    for key in ("dev_rpw_start", "dev_sa_rpw", "dev_sa_random"):
        values = [row[key] for row in rows if row[key] is not None]
        summary[f"mean_{key}"] = mean(values) if values else None
    return summary
