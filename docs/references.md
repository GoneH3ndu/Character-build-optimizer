# References (Annotated)

## Core sources

**Roughgarden, T. (2019).** *Algorithms Illuminated, Part 3: Greedy Algorithms and Dynamic Programming.* Soundlikeyourself Publishing. algorithmsilluminated.org.

Chapter 16 develops the 0/1 knapsack dynamic-programming recurrence that our `src/dynamic_prog.py` is based on. We extended the classic one-dimensional formulation to two dimensions (weight + skill points) and document the prerequisite limitation there.

**Ramos, A. T., Drago, H., & Santana, J. P. B. G. (2024).** *Character Optimization with Genetic Algorithms.* GitHub. https://github.com/ArthurTRamos/Character-Optimization-with-Genetic-Algorithms

Provides a reference GA implementation for RPG character optimization. We used it to sanity-check our bitvector representation and parameter choices (population size, tournament selection), but wrote our own implementation with a repair step appropriate to our two-budget constraint.

**(2019).** A Comparative Study of Meta-Heuristic Optimization Algorithms for 0–1 Knapsack Problem: Some Initial Results. *IEEE Xplore.* https://ieeexplore.ieee.org/abstract/document/8678633

Establishes the baseline expectation that GAs are competitive approximators for knapsack. Informed our hypothesis that the GA will run fast but leave a measurable optimality gap.

## Tools and dependencies

- **Python 3.15** — reference implementation language.
- **numpy** — numerical arrays in the plot script.
- **matplotlib** — result visualizations.
- **pytest** — correctness test runner.
- **python-pptx** — programmatic construction of the presentation deck.
- **GitHub Copilot** — coding assistant. See the Generative AI Statement in `README.md` for scope.

## Known limitations

- **DP and prerequisites.** The standard 2-D knapsack DP does not naturally encode cross-skill prerequisite dependencies in polynomial time. To keep the three algorithms comparable on identical inputs, the instance generator disables cross-skill prerequisites. A dependency-aware DP is identified as future work in the presentation.
- **Brute-force cutoff.** Brute force is not run above n = 22 because runtime exceeds 30 s. Above this size, DP's result is treated as the optimal baseline.
- **Instance generation.** Instances are randomly generated with fixed seeds to make the comparison reproducible; they are not real game datasets. Real RPG data (PoE item pools, WoW talent trees) would likely stress the algorithms differently.