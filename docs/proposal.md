Jacob Henderson
Raigon Nguyen
William Ellithorpe

1. Problem
We are investigating the Game Character Build Optimization problem. This includes a set of available equipment, pieces and skills, each with stat bonuses and costs. Given this, they select a combination that maximizes a character's overall effectiveness while respecting the game's constraints.
The input consists of n equipment items and m skills. Each equipment item has stat bonuses, a weight or slot cost, and possibly a gold cost. Each skill has stat bonuses or special effects, a skill-point cost, and possibly prerequisites. The input also includes constraint bounds: a maximum carry weight W, a maximum skill-point budget S, and possibly a slot limit. A valid solution is any subset of equipment and skills whose total weight is at most W, whose total skill-point cost is at most S, and which satisfies any prerequisite rules. A solution is better if it achieves a higher objective value, which is a weighted sum of stats such as combat power = aStrength + bDefense + cSpeed. The goal is to maximize this objective.
This problem appears in role-playing games such as World of Warcraft, Path of Exile, and Diablo, where players optimize gear and skill trees. For example, in POE they have rings as an equipment slot and they required a certain level to wear and come with its own item level and modifiers. 

2. Why This Problem?
We selected this problem because it connects to our shared interest in video games and character optimization. We have all manually tweaked builds in games, and we are curious how algorithms compare to humans and to each other. Efficiently solving this problem matters because the search space grows rapidly with the number of items and skills. In real games, players may have hundreds of pieces of equipment and dozens of skill choices, so a well-designed algorithm could help a lot. 


3. Brute-Force Approach
A brute-force algorithm gives all possible subsets of equipment and skills, checks each for constraints, computes the objective value of each valid subset, and returns the best one. For all the possibilities we would examine 2^n equipment subsets × 2^m skill subsets combinations in the worst case, before getting rid of invalid ones. For each valid combination, we would compute the weighted stat sum and track the maximum. The number of possibilities doubles with each additional item or skill. For 30 items, there are over one billion subsets. Brute force becomes impractical beyond roughly 20–30 items on typical hardware and cannot handle large real-game datasets. Brute force serves as our baseline; on small inputs it verifies the correctness of the other two algorithms.

4. Proposed Third Algorithm: Dynamic Programming
Since we are using an algorithm we still have not talked about in class, we had to look ahead to get an idea of what to do. We will adapt the Knapsack Problem solution from Algorithms Illuminated Chapter 16. The core idea is to build a table where each entry records the best objective value achievable using the first i items within a given weight budget, reusing previously computed subproblems instead of re-doing subsets. We will extend this to a second constraint (skill points) and document the recurrence as we learn it.

5. Research Question
How do brute-force, genetic, and dynamic-programming approaches to the Game Character Build problem compare in runtime and solution quality as the number of items and constraint capacities increase, and at what problem sizes does each approach become preferable?

6. Experimental Plan
We plan to compare the three algorithms across controlled input sizes and constraint configurations. We will measure: execution time, solution quality, number of operations, memory usage, success rate, and input size. We will handle randomness by running the algorithms multiple times per configuration. Along with this we will find the mean with the best and worst results. Cross checking Dynamic programming with brute force sometimes will help to verify correctness. We will generate datasets with controlled item counts, stat distributions, and capacities. 

7. Expected Challenges
1. Handling multiple constraints and dependencies will be difficult. Real builds involve weight, skill points, slot limits, and mutual exclusions. Learning more about dynamic programming and specifically knapsack while working with these constraints will be a challenge.
2. Fair comparison across algorithm types. Brute force and dynamic programming are exact, and we do not know much about genetic algorithms yet. Comparing them fairly requires consistent input generation, multiple trials, and clear reporting of variance. We must also ensure all three solve the same problem, and do not have subtle different variants.

8. Sources
Roughgarden, T. (2019). Algorithms Illuminated, Part 3: Greedy Algorithms and Dynamic Programming. Soundlikeyourself Publishing. algorithmsilluminated.org.
Ramos, A. T., Drago, H., & Santana, J. P. B. G. (2024). Character Optimization with Genetic Algorithms. GitHub. https://github.com/ArthurTRamos/Character-Optimization-with-Genetic-Algorithms.
(2019). A Comparative Study of Meta-Heuristic Optimization Algorithms for 0–1 Knapsack Problem: Some Initial Results. IEEE Xplore. https://ieeexplore.ieee.org/abstract/document/8678633.

9. Group Expectations
We plan to assign one primary algorithm per member. One person leads brute force, one leads dynamic programming, and one leads the genetic algorithm, while all members contribute to the final product. Code will be shared so everyone can review and test everything. We will try to meet once every other week (virtually or in person) but will keep communications on what we are doing through our group chat. We will also share each other documents, code, and notes to see the progress. Disagreements will be discussed openly in our group chat, with each member presenting their reasoning. We will always try to respond to each within at least 24 hours.
