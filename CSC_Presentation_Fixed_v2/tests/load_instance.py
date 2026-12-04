import json
from src.problem import BuildInstance, Item

def load(path):
    data = json.load(open(path))
    items = [Item(**d) for d in data["items"]]
    return BuildInstance(
        items=items,
        max_weight=data["max_weight"],
        max_skill_points=data["max_skill_points"],
        a=data.get("a", 1.0),
        b=data.get("b", 1.0),
        c=data.get("c", 1.0),
    )