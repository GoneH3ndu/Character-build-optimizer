# Comparing Brute Force, Genetic Algorithms, and Dynamic Programming for Game Character Build Optimization

CSC 2400 — Design of Algorithms · Fall 2026
Jacob Henderson · Raigon Nguyen · William Ellithorpe

---

## Project Overview

**Problem.** Given a set of *n* equipment items and *m* skills — each with stat bonuses, a weight or skill-point cost, and optional prerequisites — plus a maximum carry weight *W* and maximum skill-point budget *S*, choose the subset of items and skills that maximizes a character's combat power while satisfying all constraints.

**Inputs.**
- `n` equipment items: each with STR/DEF/SPD bonuses and a weight.
- `m` skills: each with bonuses, a skill-point cost, and an optional prerequisite skill.
- Budgets: `W` (max total weight), `S` (max total skill points).

**Output.** A subset of items + skills whose total weight ≤ `W`, total skill cost ≤ `S`, all prerequisites satisfied, and whose **combat power = a·STR + b·DEF + c·SPD** is maximal.

**What makes a solution optimal.** A valid solution is any subset satisfying the two budget constraints and all prerequisites. The optimal solution is the valid subset with the highest objective value.

**Why it matters.** This is the core optimization loop in every loot-driven RPG (World of Warcraft, Path of Exile, Diablo): hundreds of possible items, dozens of skills, and interlocking constraints. Efficient solving matters for build planners and in-game recommender systems.

---

## Team Members

| Member | Primary Responsibility |
|---|---|
| Jacob Henderson | Brute-force implementation, experiment driver, repository/documentation |
| Raigon Nguyen | Genetic algorithm, fitness design, solution-quality analysis |
| William Ellithorpe | Dynamic programming, correctness testing, presentation lead |

All members contributed to experimental design, result analysis, and the final presentation.

---

## Algorithms

### 1. Brute Force (`src/brute_force.py`)

Systematically enumerates every possible subset of items and skills — all `2ⁿ` bitmasks. For each subset it checks validity (weight, skill points, prerequisites) and computes the combat-power objective, tracking the best valid subset. **Guaranteed optimal** because every subset is examined. Time complexity **O(2ⁿ · n)**. This serves as the correctness baseline against which the other two algorithms are validated on small instances.

### 2. Genetic Algorithm (`src/genetic.py`)

Candidate solutions are represented as **bitvectors** — one bit per item/skill, where `1` means "take it." Fitness is combat power if the build is valid, else `−1`. Evolution uses:
- **Tournament selection** (k=3)
- **Uniform crossover** (each gene from a random parent)
- **Bit-flip mutation** (p = 0.02 per gene)
- **Repair** by dropping random items until feasible

Parameters: population 80, 150 generations, 5 random seeds per instance. It is an approximator — fast at any input size, but not guaranteed optimal.

### 3. Dynamic Programming (`src/dynamic_prog.py`)

Two-dimensional 0/1 knapsack over `dp[w][s]` = best value using the first `i` items with weight ≤ `w` and skill points ≤ `s`. The recurrence compares skipping item `i` against taking it (adding its value to the best solution at reduced budgets). **Optimal** when cross-skill prerequisites are disabled. Time complexity **O(n · W · S)** — pseudo-polynomial. Prerequisite handling is documented as a limitation in `docs/references.md`; for fair comparison across all three algorithms, cross-skill prerequisites are disabled in the experiment generator.

---

## Building and Running

### Dependencies

Python 3.10+ (developed on 3.15). Install:

```bash
python -m pip install -r requirements.txt
```

`requirements.txt` lists `numpy`, `matplotlib`, `pytest`.

### Run the correctness test

```bash
python -m tests.test_correctness
```

Expected output: `DP == brute force on all tested instances OK`

### Run the experiments

```bash
python -m experiments.run_experiments
```

Runs all three algorithms across n = 6 … 20 on 10 random instances per size (5 GA seeds per instance). Writes `experiments/results/results.csv`. Runtime ~1–3 minutes on typical hardware; brute force at n = 20 dominates the cost.

### Generate the result graphs

```bash
python experiments/plot.py
```

Produces `experiments/results/runtime.png` and `experiments/results/quality.png`.

### Build the presentation deck

```bash
python -m pip install python-pptx qrcode[pil]
python presentation/build_deck.py
```

Produces `presentation/Character_Build_Optimization.pptx`.

### One-shot build via Makefile

```bash
make all      # install + test + experiments + plots + deck
make test     # correctness test only
make clean    # remove generated artifacts
```

On Windows without `make`, run the individual `python -m ...` commands above.

---

## Example Input and Output

**Input** (n = 4 items, m = 4 skills, W = 12, S = 6):

```
Item       STR  DEF  SPD  Weight
1. Sword     10    0    5     4
2. Shield     0   12    0     6
3. Ring       5    5    5     3
4. Boots      0    0   15     2

Skills require skill points; capacities: W = 12, S = 6
```

**Output** from all three algorithms (they agree on this instance):

```
Best build:  {1., 3., 4.}
Total weight:  9   (≤ 12 ✓)
Total SP:      4   (≤ 6  ✓)
Combat power:  40
```

Brute force at n = 8 enumerates 256 subsets in ~0.9 ms; DP fills 91 table cells in ~0.2 ms; the GA (best of 5 seeds) returns the same optimal answer in ~18 ms. A full trace of this instance is on slide 7 of the presentation.

---

## Experimental Results

### Hardware

All experiments were run on a machine with the following specifications:
- **CPU:** 13th Gen Intel(R) Core(TM) i7-13620H
- **RAM:** 16 GB DDR5
- **OS:** Windows 11
- **Language:** Python 3.15

**Design.** All three algorithms run on **identical instances** generated by `src/problem.py` with a fixed seed per trial. Sizes n = 6 … 20 (10 instances per size). GA repeated on 5 seeds per instance to report variance. Brute force cutoff at n = 22 (predicted > 30 s). Prerequisites disabled across all three algorithms so DP remains exact. DP cross-checked against brute force on every instance.

**Metrics.** Wall-clock runtime (seconds), operation count, optimality gap vs. brute-force optimum.

**Results.**
- Raw data: [`experiments/results/results.csv`](experiments/results/results.csv)
- Runtime comparison: [`experiments/results/runtime.png`](experiments/results/runtime.png)
- Solution quality: [`experiments/results/quality.png`](experiments/results/quality.png)

**Summary.** Brute force is exponential — practical up to ~20 items. DP matches brute force exactly while running orders of magnitude faster at larger sizes. The GA runs in roughly constant time across all sizes but exhibits a measurable optimality gap that grows slightly with n and has substantial seed-to-seed variance.

---

## Generative AI Statement

**Model used:** GitHub Copilot (via the VS Code Copilot extension).

**Scope of assistance:**
- Boilerplate code generation
- Drafting unit-test assertions and Markdown structure.

**Not assisted by AI:**
- The design of all three algorithms (brute force, genetic, dynamic programming).
- The problem definition, instance generator logic, and objective function.
- The choice of experimental parameters (population size, generations, mutation rate, seed handling).
- Analysis and interpretation of experimental results.
- All final code review and debugging decisions.

All algorithm implementations, experimental design, and conclusions are the authors' own work. The AI outputs were used as a starting point and reviewed line by line; final submitted content is fully understood and defensible by every team member.

---

## Repository Structure

```
character-build-optimizer/
├── README.md
├── .gitignore
├── requirements.txt
├── Makefile
├── src/               # three algorithm implementations
├── tests/             # correctness tests + sample inputs/outputs
├── experiments/       # experiment driver, plot script, results
├── docs/              # proposal and references
└── presentation/      # deck build script, HTML preview, QR code
```

---

## References

See [`docs/references.md`](docs/references.md) for the full annotated list. Primary sources:

- Roughgarden, T. (2019). *Algorithms Illuminated, Part 3: Greedy Algorithms and Dynamic Programming.* Soundlikeyourself Publishing.
- Ramos, A. T., Drago, H., & Santana, J. P. B. G. (2024). *Character Optimization with Genetic Algorithms.* GitHub.
- (2019). A Comparative Study of Meta-Heuristic Optimization Algorithms for 0–1 Knapsack Problem. *IEEE Xplore*.