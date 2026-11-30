import random
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class Item:
    """An equipment piece or skill."""
    name: str
    strength: int
    defense: int
    speed: int
    weight: int          # equipment weight
    skill_cost: int = 0  # 0 for equipment
    prereq: Optional[int] = None  # index of required skill (None = no prereq)
    is_skill: bool = False

    def combat_power(self, a: float = 1.0, b: float = 1.0, c: float = 1.0) -> float:
        return a * self.strength + b * self.defense + c * self.speed


@dataclass
class BuildInstance:
    items: List[Item]
    max_weight: int
    max_skill_points: int
    a: float = 1.0
    b: float = 1.0
    c: float = 1.0

    def objective(self, selected: List[int]) -> float:
        return sum(
            self.items[i].combat_power(self.a, self.b, self.c)
            for i in selected
        )

    def is_valid(self, selected: List[int]) -> bool:
        sel = set(selected)
        total_w = sum(self.items[i].weight for i in sel)
        total_sp = sum(self.items[i].skill_cost for i in sel)
        if total_w > self.max_weight or total_sp > self.max_skill_points:
            return False
        for i in sel:
            p = self.items[i].prereq
            if p is not None and p not in sel:
                return False
        return True


def generate_instance(
    n_items: int,
    n_skills: int,
    seed: int = 0,
    enable_prereqs: bool = False,
) -> BuildInstance:
    """Generate a random instance with controlled size.

    When enable_prereqs=False (default for baseline DP comparison), all skill
    prerequisites are None so every algorithm solves the exact same 2D-budget
    0/1 knapsack problem.
    """
    rng = random.Random(seed)
    items: List[Item] = []
    for i in range(n_items):
        items.append(Item(
            name=f"Equip{i}",
            strength=rng.randint(1, 20),
            defense=rng.randint(1, 20),
            speed=rng.randint(1, 20),
            weight=rng.randint(1, 10),
        ))
    for j in range(n_skills):
        prereq = None
        if enable_prereqs and j > 0 and rng.random() < 0.3:
            prereq = n_items + rng.randrange(j)
        items.append(Item(
            name=f"Skill{j}",
            strength=rng.randint(1, 15),
            defense=rng.randint(1, 15),
            speed=rng.randint(1, 15),
            weight=0,
            skill_cost=rng.randint(1, 8),
            prereq=prereq,
            is_skill=True,
        ))
    max_w = int(0.4 * sum(it.weight for it in items)) + 1
    max_sp = int(0.4 * sum(it.skill_cost for it in items)) + 1
    return BuildInstance(items, max_w, max_sp)
