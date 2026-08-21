# IT3012 - Intelligent Agents
## Practical 04: Informed Search (A* Search)
**Student Index:** IT24102678

---

### Part 2: Theoretical Evaluation

#### 1. (Understand) What is the key difference between how Uniform-Cost Search (UCS) and A* Search prioritize which node to explore next?

*   **Uniform-Cost Search (UCS):** Prioritizes node expansion based solely on the actual path cost accumulated from the start node to the current node, $g(n)$. It expands the node with the lowest $g(n)$ first, exploring radially in all directions.
*   **A\* Search:** Prioritizes node expansion using the evaluation function $f(n) = g(n) + h(n)$, which combines the path cost so far, $g(n)$, and an estimated cost to the goal, $h(n)$ (the heuristic function). This allows A\* to focus its search in the direction of the goal, exploring fewer unnecessary nodes.

---

#### 2. (Analyze) In Step 1.1, you used Manhattan Distance. Why is Manhattan Distance considered an "admissible" heuristic for this specific 4-way movement grid, and what would happen to your A* algorithm if the heuristic was NOT admissible?

*   **Admissibility of Manhattan Distance:** A heuristic is admissible if it never overestimates the actual cost to reach the goal. On a 4-way grid (Up, Down, Left, Right movement), the minimum steps needed to reach the goal without obstacles is exactly the Manhattan distance. Introducing walls/obstacles can only increase or keep the path length the same; it can never make it shorter. Thus, the Manhattan distance is always less than or equal to the true shortest path cost ($h(n) \le h^*(n)$).
*   **If the Heuristic was NOT Admissible:** If $h(n)$ overestimates the true cost to the goal, the A\* algorithm loses its guarantee of optimality. The search may overestimate the cost of the path through the optimal node and pop a sub-optimal node from the priority queue first, resulting in a sub-optimal path.

---

#### 3. (Evaluate) If we modified `visual_grid_game.py` to allow the agent to move diagonally (8-way movement), would Manhattan distance still be an admissible heuristic? Why or why not? Which metric should you switch to?

*   **Is Manhattan Distance Admissible for 8-way Movement?** No, it would not be admissible.
*   **Reason:** With diagonal movement allowed, the agent can traverse from $(0, 0)$ to $(1, 1)$ in a single diagonal step (cost = $1$), whereas the Manhattan distance is $1 + 1 = 2$. Since $h(\text{Manhattan}) = 2 > h^*(\text{Actual}) = 1$, the heuristic overestimates the cost, violating admissibility.
*   **Metric to Switch To:** You should switch to **Chebyshev Distance** ($h(n) = \max(|x_1 - x_2|, |y_1 - y_2|)$) if diagonal moves have the same cost as cardinal moves (cost = $1$), or **Octile Distance** if diagonal moves cost $\sqrt{2} \approx 1.414$. Alternatively, **Euclidean Distance** ($h(n) = \sqrt{(x_1 - x_2)^2 + (y_1 - y_2)^2}$) remains admissible for 8-way movement.

---

#### 4. (Create) When targeting multiple food items simultaneously, calculating the distance to just the single closest food item is a weak heuristic. Propose (in text) a stronger heuristic for navigating the grid to eat ALL remaining food efficiently.

*   **Proposed Strong Heuristic (Minimum Spanning Tree - MST):**
    A highly effective and admissible heuristic for this Traveling Salesperson Problem (TSP)-like scenario is to construct a **Minimum Spanning Tree (MST)** over the set of remaining food positions plus the agent's current position.
    
    *   **Cost Estimation:** The heuristic value $h(n)$ is defined as the total weight (sum of edge costs) of the MST.
    *   **Admissibility:** Since the agent must visit every food item, any valid path visiting all food items is a spanning tree (or a superset of one). The MST represents the absolute shortest possible tree structure connecting all these nodes. Therefore, the cost of the MST will never exceed the actual shortest path cost to collect all food, making it a robust, admissible, and much stronger heuristic than simply targeting the single closest food item.
