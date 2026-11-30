import random
from typing import List, Tuple
from .problem import BuildInstance


def _repair(sel: List[int], inst: BuildInstance, rng: random.Random) -> List[int]:
    """Drop random items until budget-feasible (seeded for full reproducibility)."""
    sel = list(sel)
    while sel and not inst.is_valid(sel):
        sel.pop(rng.randrange(len(sel)))
    return sel


def genetic_algorithm(
    inst: BuildInstance,
    pop_size: int = 80,
    generations: int = 150,
    mutation_rate: float = 0.02,
    tournament_k: int = 3,
    seed: int = 0,
) -> Tuple[float, List[int], int]:
    """Bitvector Genetic Algorithm with tournament selection, uniform crossover,
    bit-flip mutation, elitism (top 2), and random repair.

    Stops after a fixed budget of `generations` iterations.
    Returns (best_value, best_subset, candidate_evaluations_count).
    """
    rng = random.Random(seed)
    n = len(inst.items)
    evals = 0

    def fitness(genome: List[int]) -> float:
        nonlocal evals
        evals += 1
        sel = [i for i in range(n) if genome[i]]
        if not inst.is_valid(sel):
            return -1.0
        return inst.objective(sel)

    pop: List[List[int]] = []
    for _ in range(pop_size):
        raw = [i for i in range(n) if rng.random() < 0.1]
        repaired = set(_repair(raw, inst, rng))
        pop.append([1 if i in repaired else 0 for i in range(n)])

    for _ in range(generations):
        scored = sorted(((fitness(g), g) for g in pop), key=lambda x: -x[0])
        new_pop = [g[:] for _, g in scored[:2]]

        while len(new_pop) < pop_size:
            def pick() -> int:
                cand = [rng.randrange(pop_size) for _ in range(tournament_k)]
                return max(cand, key=lambda idx: scored[idx][0])

            p1, p2 = scored[pick()][1], scored[pick()][1]
            child = [p1[i] if rng.random() < 0.5 else p2[i] for i in range(n)]
            for i in range(n):
                if rng.random() < mutation_rate:
                    child[i] ^= 1

            sel = _repair([i for i in range(n) if child[i]], inst, rng)
            sel_set = set(sel)
            new_pop.append([1 if i in sel_set else 0 for i in range(n)])

        pop = new_pop

    best = max(pop, key=fitness)
    best_sel = [i for i in range(n) if best[i]]
    return fitness(best), best_sel, evals
