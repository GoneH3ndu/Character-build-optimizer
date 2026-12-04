import os, sys
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from tests.load_instance import load
from src.brute_force import brute_force
from src.dynamic_prog import dp_knapsack
from src.genetic import genetic_algorithm

def test_tiny_instance():
    inst = load("tests/test_inputs/tiny_instance.json")
    bf, bf_sel, _ = brute_force(inst)
    dp, dp_sel, _ = dp_knapsack(inst)
    ga, ga_sel, _ = genetic_algorithm(inst, seed=42)
    
    # The optimal build is {0, 2, 3} (Sword, Ring, Boots)
    assert bf == 45.0
    assert dp == 45.0
    assert ga == 45.0

if __name__ == "__main__":
    inst = load("tests/test_inputs/tiny_instance.json")
    bf, bf_sel, _ = brute_force(inst)
    dp, dp_sel, _ = dp_knapsack(inst)
    ga, ga_sel, _ = genetic_algorithm(inst, seed=42)
    print(f"Brute force returned: {bf}")
    print(f"DP returned: {dp}")
    print(f"GA returned: {ga}")