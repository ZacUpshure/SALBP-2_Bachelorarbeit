class Instance:
    def __init__(self, name: str, n: int, task_time: dict[int, int], precedence: list[tuple[int, int]]):
        self.name = name
        self.n = n
        self.task_time = task_time
        self.precedence = precedence
        
    def __repr__(self):
        return (f"Instance(name={self.name}, "
                f"n={self.n}, "
                f"task_times={self.task_time}, "
                f"precedences={self.precedence})")