# ---------------------------------------------------------------------------
# KI-GENERIERT: vollständige Datei erstellt von Claude Opus 5.5 (Anthropic)
# am 14.12.2026 auf Anweisung des Autors. KI: K18. Siehe docs/KI_Nutzung.md.
# Grund: Die geplante Bearbeitungszeit für die Implementierung war abgelaufen.
# Ab diesem Stand (14.12.2026) wurde der verbleibende Quelltext KI-generiert.
# ---------------------------------------------------------------------------
"""Tests für Auswertung, Export, Solver und den gesamten Ablauf.

Ausführen (im Ordner salbp_2):
    python -m unittest discover -s tests -v
"""

import csv
import json
import random
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))

from salbp_2.evaluation.evaluation_job import (InstanceRow, Result,  # noqa: E402
                                               lower_bound, per_instance, summary)
from salbp_2.experiment.config_loader import ConfigError, build_settings  # noqa: E402
from salbp_2.export.export_job import export_all, save_csv  # noqa: E402
from salbp_2.data.parser import parse  # noqa: E402
from salbp_2.solvers.random_solver import random_solver  # noqa: E402
from salbp_2.solvers.rpw_solver import rpw_solver  # noqa: E402
from salbp_2.solvers.sa_solver import list_to_dict, objective, simulated_annealing  # noqa: E402
from salbp_2.data.utils import (convert_predeccessor, convert_successors,  # noqa: E402
                   dict_to_list, is_valid)

EXAMPLE = Path(__file__).resolve().parent / "data" / "input.txt"   # Instanz mit n = 50 aus dem Datensatz
M = 7


def hand_results() -> list[Result]:
    """2 Instanzen x 2 Seeds, Werte im Kopf nachrechenbar, absichtlich gemischt."""
    data = [("B", "SA-RPW", 1, 200), ("A", "SA-RPW", 1, 100),
            ("A", "SA-RPW", 2, 102), ("A", "SA-Zufall", 1, 104),
            ("A", "SA-Zufall", 2, 106), ("B", "SA-Zufall", 1, 199),
            ("B", "SA-RPW", 2, 201), ("B", "SA-Zufall", 2, 200)]
    return [{"instance": i, "variant": v, "c": c} for i, v, _seed, c in data]


class TestEvaluation(unittest.TestCase):
    def test_per_instance_means_and_order(self):
        rows = per_instance(hand_results())
        self.assertEqual([r["instance"] for r in rows], ["A", "B"])
        self.assertEqual(rows[0]["c_rpw"], 101)
        self.assertEqual(rows[0]["c_random"], 105)
        self.assertEqual(rows[1]["c_rpw"], 200.5)
        self.assertEqual(rows[1]["c_random"], 199.5)

    def test_per_instance_missing_variant_raises(self):
        incomplete = [r for r in hand_results()
                      if not (r["instance"] == "B" and r["variant"] == "SA-Zufall")]
        with self.assertRaises(KeyError):
            per_instance(incomplete)

    def test_summary_counts_and_mean(self):
        s = summary(per_instance(hand_results()))
        self.assertEqual((s["rpw_better"], s["equal"], s["rpw_worse"]), (1, 0, 1))
        expected = ((105 - 101) / 105 * 100 + (199.5 - 200.5) / 199.5 * 100) / 2
        self.assertAlmostEqual(s["mean_diff_percent"], expected)

    def test_summary_equal(self):
        row: InstanceRow = {"instance": "X", "c_rpw": 50, "c_random": 50}
        s = summary([row])
        self.assertEqual(s["equal"], 1)
        self.assertEqual(s["mean_diff_percent"], 0)

    def test_lower_bound(self):
        self.assertEqual(lower_bound(parse(EXAMPLE).task_time, M), 1040)  # Arbeitslast
        self.assertEqual(lower_bound({1: 5, 2: 3, 3: 4, 4: 6, 5: 2, 6: 4}, 3), 8)
        self.assertEqual(lower_bound({1: 10, 2: 1, 3: 1}, 3), 10)  # längster Vorgang


class TestExport(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_csv_roundtrip(self):
        rows = per_instance(hand_results())
        path = self.tmp / "sub" / "per_instance.csv"
        save_csv(rows, path)
        with open(path, newline="", encoding="utf-8") as f:
            back = list(csv.DictReader(f))
        self.assertEqual([r["instance"] for r in back], ["A", "B"])
        self.assertEqual(float(back[1]["c_rpw"]), 200.5)

    def test_export_all_writes_three_files(self):
        rows = per_instance(hand_results())
        experiment: dict[str, Any] = {"config": {"m": M, "seed": 1, "time_budget": 1},
                      "results": hand_results()}
        export_all(self.tmp, rows, summary(rows), experiment)
        for name in ("per_instance.csv", "summary.json", "raw_results.json"):
            self.assertTrue((self.tmp / name).exists(), name)
        data = json.loads((self.tmp / "summary.json").read_text(encoding="utf-8"))
        self.assertEqual(data["config"]["m"], M)
        self.assertEqual(data["summary"]["rpw_better"], 1)


class TestSolversOnExample(unittest.TestCase):
    """Validator-Prüfung: Zulässigkeit, Vorrang, Taktzeit auf der Beispielinstanz."""

    @classmethod
    def setUpClass(cls):
        cls.inst = parse(EXAMPLE)
        cls.T = cls.inst.task_time
        cls.succ = convert_successors(cls.inst.precedence)
        cls.pred = convert_predeccessor(cls.inst.precedence)
        cls.lb = lower_bound(cls.T, M)

    def check(self, assignment: list[list[int]], c: float) -> None:
        self.assertTrue(is_valid(assignment, c, self.T, self.inst.precedence, M))
        self.assertGreaterEqual(c, self.lb)

    def test_validator_detects_violation(self):
        _c, a = rpw_solver(self.inst, M)
        sol = list_to_dict(a)
        i, j = self.inst.precedence[0]
        sol[i], sol[j] = M - 1, 0          # Vorgänger hinter Nachfolger
        bad = dict_to_list(sol, M)
        self.assertFalse(is_valid(bad, objective(sol, self.T), self.T,
                                  self.inst.precedence, M))

    def test_rpw(self):
        c, a = rpw_solver(self.inst, M)
        self.check(a, c)

    def test_random(self):
        for seed in range(5):
            c, a = random_solver(self.pred, self.T, M, seed)
            self.check(a, c)

    def test_sa_not_worse_than_start(self):
        c0, a0 = rpw_solver(self.inst, M)
        best, c = simulated_annealing(list_to_dict(a0),
                                      objective=lambda s: objective(s, self.T),
                                      pred=self.pred, succ=self.succ, m=M,
                                      rng=random.Random(1))
        self.check(dict_to_list(best, M), c)
        self.assertLessEqual(c, c0)


class TestConfig(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "daten").mkdir()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def write(self, text: str) -> Path:
        path = self.tmp / "experiment.toml"
        path.write_text(text, encoding="utf-8")
        return path

    def test_file_values_and_relative_paths(self):
        path = self.write('data = "daten"\nm = 5\nseed = 3\ntime_budget = 10\n')
        s = build_settings(path, {})
        self.assertEqual(s.data, (self.tmp / "daten").resolve())  # relativ zur Datei
        self.assertEqual((s.m, s.seed, s.time_budget), (5, 3, 10.0))
        self.assertEqual(s.out, (self.tmp / "results").resolve())

    def test_command_line_overrides_file(self):
        path = self.write('data = "daten"\nm = 5\n')
        s = build_settings(path, {"m": 9, "seed": None})
        self.assertEqual(s.m, 9)        # Kommandozeile gewinnt
        self.assertEqual(s.seed, 42)    # nicht angegeben -> Standardwert

    def test_unknown_key_is_rejected(self):
        path = self.write('data = "daten"\nstations = 7\n')   # Tippfehler statt m
        with self.assertRaises(ConfigError):
            build_settings(path, {})

    def test_missing_data_folder(self):
        path = self.write('data = "gibt_es_nicht"\n')
        with self.assertRaises(ConfigError):
            build_settings(path, {})

    def test_invalid_m(self):
        path = self.write('data = "daten"\nm = 0\n')
        with self.assertRaises(ConfigError):
            build_settings(path, {})

    def test_without_file_needs_data(self):
        with self.assertRaises(ConfigError):
            build_settings(None, {})


class TestPipeline(unittest.TestCase):
    def test_end_to_end(self):
        tmp = Path(tempfile.mkdtemp())
        try:
            data = tmp / "data"
            data.mkdir()
            shutil.copy(EXAMPLE, data / "instance_n=50_1.alb")
            config = tmp / "experiment.toml"
            config.write_text(f'data = "data"\nm = {M}\nseed = 3\n'
                              'time_budget = 1\nout = "out"\n', encoding="utf-8")
            argv = ["salbp-2", "--config", str(config)]
            from salbp_2.pipeline import pipeline_controller
            with mock.patch.object(sys, "argv", argv):
                pipeline_controller.main()
            run_dirs = list((tmp / "out").iterdir())
            self.assertEqual(len(run_dirs), 1)
            for name in ("per_instance.csv", "summary.json",
                         "raw_results.json", "run.log", "experiment.toml"):
                self.assertTrue((run_dirs[0] / name).exists(), name)
        finally:
            import logging
            for h in logging.getLogger("salbp2").handlers:
                h.close()
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
