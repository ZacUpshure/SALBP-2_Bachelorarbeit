class Configuration:
    def __init__(self, seed: int, m: int, time_budget: float):
        self.seed = seed
        self.m = m
        self.time_budget = time_budget

    def __repr__(self):
        return (f"Experiment Configurations:" 
                f"( seed={self.seed}, "
                f"m={self.m} stations, "
                f"time_budget={self.time_budget}s )")