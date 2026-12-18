import re
from salbp_2.data.instance_class import Instance
from pathlib import Path

def parse(filepath: str | Path) -> Instance:
    n: int = 0
    task_time: dict[int, int] = {}
    precedence: list[tuple[int, int]] = []
    section = ""

    instance_name = Path(filepath).stem

    with open(filepath, encoding="utf-8") as f:
        for line in f:
            clean_line = line.strip()
            if not clean_line:
                continue

            if clean_line.startswith("<") and clean_line.endswith(">"):
                section = clean_line
                continue

            if section == "<number of tasks>":
                n = int(clean_line)
            elif section == "<task times>":
                task, time = clean_line.split()
                task_time[int(task)] = int(time)
            elif section == "<precedence relations>":
                pred, succ = clean_line.split(",")
                precedence.append((int(pred), int(succ)))

    return Instance(
        name=instance_name,
        n=n,
        task_time=task_time,
        precedence=precedence,
    )

def parse_folder(folder_path: str | Path, pattern: str = "*.alb") -> list[Instance]:
    folder = Path(folder_path)
    ### AI generated -- Gemini (KI: K20)
    ### ---start
    def sort_key(path: Path):
        return [int(text) if text.isdigit() else text.lower() for text in re.split(r"(\d+)", path.name)]
    
    files = sorted(folder.glob(pattern), key=sort_key)
    ### ---end

    instances: list[Instance] = []

    for file_path in files:
        instances.append(parse(file_path))
        
    return instances

