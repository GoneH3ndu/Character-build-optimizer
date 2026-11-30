import csv
import os
import statistics
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.problem import generate_instance
from src.brute_force import brute_force
from src.dynamic_prog import dp_knapsack
from src.genetic import genetic_algorithm

SIZES = [6, 8, 10, 12, 14, 16, 18, 20]
N_ITEMS = lambda n: n // 2
N_SKILLS = lambda n: n - n // 2
TRIALS = 10
GA_SEEDS = [0, 1, 2, 3, 4]


def run() -> None:
    rows = []
    for n in SIZES:
        for trial in range(TRIALS):
            inst = generate_instance(
                N_ITEMS(n), N_SKILLS(n), seed=1000 * n + trial, enable_prereqs=False
            )

            t0 = time.perf_counter()
            bf_val, _, bf_ops = brute_force(inst)
            bf_time = time.perf_counter() - t0

            t0 = time.perf_counter()
            dp_val, _, dp_ops = dp_knapsack(inst)
            dp_time = time.perf_counter() - t0

            assert abs(bf_val - dp_val) < 1e-6, (
                f"DP/BF mismatch at n={n}, trial={trial}: bf={bf_val}, dp={dp_val}"
            )

            ga_vals, ga_times, ga_ops_list = [], [], []
            for s in GA_SEEDS:
                t0 = time.perf_counter()
                v, _, o = genetic_algorithm(inst, seed=s)
                ga_times.append(time.perf_counter() - t0)
                ga_vals.append(v)
                ga_ops_list.append(o)

            ga_mean_val = statistics.mean(ga_vals)
            ga_gap_pct = (
                ((bf_val - ga_mean_val) / bf_val * 100.0) if bf_val > 0 else 0.0
            )
            ga_best_gap_pct = (
                ((bf_val - max(ga_vals)) / bf_val * 100.0) if bf_val > 0 else 0.0
            )

            rows.append(
                dict(
                    n=n,
                    trial=trial,
                    max_weight=inst.max_weight,
                    max_skill_points=inst.max_skill_points,
                    bf_time=bf_time,
                    bf_val=bf_val,
                    bf_ops=bf_ops,
                    dp_time=dp_time,
                    dp_val=dp_val,
                    dp_ops=dp_ops,
                    ga_time=statistics.mean(ga_times),
                    ga_val=ga_mean_val,
                    ga_val_best=max(ga_vals),
                    ga_val_worst=min(ga_vals),
                    ga_gap_pct=ga_gap_pct,
                    ga_best_gap_pct=ga_best_gap_pct,
                    ga_ops_mean=statistics.mean(ga_ops_list),
                )
            )
        print(f"Completed n={n} ({TRIALS} trials)")

    out_dir = os.path.join(os.path.dirname(__file__), "results")
    os.makedirs(out_dir, exist_ok=True)
    csv_path = os.path.join(out_dir, "results.csv")
    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {len(rows)} rows to {csv_path}")

    n20 = [r for r in rows if r["n"] == 20]
    bf_n20 = statistics.mean(r["bf_time"] for r in n20)
    dp_n20 = statistics.mean(r["dp_time"] for r in n20)
    ratio_n20 = bf_n20 / dp_n20 if dp_n20 > 0 else 0.0
    overall_ga_gap = statistics.mean(r["ga_gap_pct"] for r in rows)
    n20_ga_gap = statistics.mean(r["ga_gap_pct"] for r in n20)
    print("\n--- SUMMARY FOR SLIDES ---")
    print(f"BF / DP speedup ratio at n=20: {ratio_n20:.1f}x")
    print(f"GA mean optimality gap (all 80 instances): {overall_ga_gap:.2f}%")
    print(f"GA mean optimality gap (at n=20):          {n20_ga_gap:.2f}%")


if __name__ == "__main__":
    run()
