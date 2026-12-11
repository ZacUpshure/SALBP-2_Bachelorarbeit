from pathlib import Path
from parser import parse_folder
from experiment_runner import run_experiment
from typing import Any
from config_class import Configuration

data_dir = Path("/Users/aaronengelmann/Desktop/bachelorarbeit_code/data")

all_instances = parse_folder(data_dir)
config = Configuration(seed=42, m=7, time_budget=60)
experiment_1: dict[str, Any] = run_experiment(all_instances, 
                                              m=config.m, 
                                              seed=config.seed, 
                                              time_budget=config.time_budget)

first = experiment_1["results"][0]
print(first)                 # der ganze erste Eintrag
print(first["instance"])     # Name der Instanz
print(first["variant"])      # "SA-RPW"
print(first["c"])            # Taktzeit

print(experiment_1["config"]["m"])   # 7