from typing import List, Tuple
from .problem import BuildInstance


def brute_force(inst: BuildInstance) -> Tuple[float, List[int], int]:
    """Exhaustive enumeration of all 2^n subsets.
    Returns (best_value, best_subset, operations_count)."""
    n = len(inst.items)
    best_val = 0.0
    best_set: List[int] = []
    ops = 0
    for mask in range(1 << n):
        ops += 1
        sel = [i for i in range(n) if mask & (1 << i)]
        if not inst.is_valid(sel):
            continue
        val = inst.objective(sel)
        if val > best_val:
            best_val = val
            best_set = sel
    return best_val, best_set, ops
