import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.problem import generate_instance
from src.brute_force import brute_force
from src.dynamic_prog import dp_knapsack


def test_dp_matches_bruteforce():
    for n in range(4, 13):
        for seed in range(5):
            inst = generate_instance(n // 2, n - n // 2, seed=seed, enable_prereqs=False)
            bf, _, _ = brute_force(inst)
            dp, _, _ = dp_knapsack(inst)
            assert abs(bf - dp) < 1e-6, f"mismatch n={n} seed={seed}: bf={bf} dp={dp}"
    print("DP == brute force on all tested instances")


if __name__ == "__main__":
    test_dp_matches_bruteforce()
