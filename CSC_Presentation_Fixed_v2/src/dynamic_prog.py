from typing import List, Tuple
from .problem import BuildInstance


def dp_knapsack(inst: BuildInstance) -> Tuple[float, List[int], int]:
    """2D 0/1 knapsack over carry weight (0..W) and skill points (0..S).

    Assumes prerequisites are disabled (it.prereq is None), which guarantees
    an exact global optimum in O(n * W * S) time and O(W * S) space.
    Returns (best_value, best_subset, operations_count).
    """
    for it in inst.items:
        if it.prereq is not None:
            raise ValueError(
                "dp_knapsack assumes prerequisites are disabled; "
                "set enable_prereqs=False when generating instances."
            )

    items = inst.items
    n = len(items)
    W = inst.max_weight
    S = inst.max_skill_points

    NEG = float("-inf")
    dp = [[NEG] * (S + 1) for _ in range(W + 1)]
    dp[0][0] = 0.0
    ops = 0

    for it in items:
        val = it.combat_power(inst.a, inst.b, inst.c)
        for w in range(W, it.weight - 1, -1):
            for s in range(S, it.skill_cost - 1, -1):
                ops += 1
                prev = dp[w - it.weight][s - it.skill_cost]
                if prev != NEG and prev + val > dp[w][s]:
                    dp[w][s] = prev + val

    best_w, best_s, best_val = 0, 0, dp[0][0]
    for w in range(W + 1):
        for s in range(S + 1):
            if dp[w][s] > best_val:
                best_val = dp[w][s]
                best_w, best_s = w, s

    chosen: List[int] = []
    w, s = best_w, best_s
    for idx in range(n - 1, -1, -1):
        it = items[idx]
        if w >= it.weight and s >= it.skill_cost:
            val = it.combat_power(inst.a, inst.b, inst.c)
            if abs(dp[w][s] - (dp[w - it.weight][s - it.skill_cost] + val)) < 1e-9:
                chosen.append(idx)
                w -= it.weight
                s -= it.skill_cost
    chosen.reverse()
    return best_val, chosen, ops
