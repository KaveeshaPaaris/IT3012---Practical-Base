# agent.py
from collections import deque
import heapq
import random
import math

from visual_grid_game import SimpleReflexAgent, ModelBasedAgent
from logic_engine import KnowledgeBase

class SearchAgent:
    """A search agent that plans offline using BFS, DFS, or UCS."""

    def __init__(self):
        self.plan = []
        self.active_algo = 'BFS'
        self.kb = KnowledgeBase()
        self.kb.tell_rule(['TargetVisible', 'HasDust'], 'SafeToEngage')
        self.kb.tell_rule(['SafeToEngage', 'BloodseekerMissing'], 'Retreat')

    def manhattan_distance(self, pos, goal):
        """Calculates Manhattan distance: h(n) = |x1 - x2| + |y1 - y2|"""
        return abs(pos[0] - goal[0]) + abs(pos[1] - goal[1])

    def euclidean_distance(self, pos, goal):
        """Calculates Euclidean distance: h(n) = sqrt((x1 - x2)^2 + (y1 - y2)^2)"""
        return math.sqrt((pos[0] - goal[0])**2 + (pos[1] - goal[1])**2)

        
    def _get_successors(self, state, walls, grid_size):
        """Returns valid adjacent states and the action to get there."""
        x, y = state
        width, height = grid_size
        walls_set = set(walls)
        
        # Legacy directional commands that move the agent globally
        successors = []
        # Action ordering typically follows some consistent rule, here Up, Down, Left, Right
        if y + 1 < height and (x, y + 1) not in walls_set:
            successors.append(('Up', (x, y + 1)))
        if y - 1 >= 0 and (x, y - 1) not in walls_set:
            successors.append(('Down', (x, y - 1)))
        if x - 1 >= 0 and (x - 1, y) not in walls_set:
            successors.append(('Left', (x - 1, y)))
        if x + 1 < width and (x + 1, y) not in walls_set:
            successors.append(('Right', (x + 1, y)))
            
        return successors

    def bfs_search(self, start_pos, goal_pos, walls, grid_size):
        if start_pos == goal_pos:
            return []
            
        frontier = deque([(start_pos, [])])
        reached = {start_pos}
        
        while frontier:
            state, path = frontier.popleft()
            if state == goal_pos:
                return path
                
            for action, next_state in self._get_successors(state, walls, grid_size):
                if next_state not in reached:
                    reached.add(next_state)
                    frontier.append((next_state, path + [action]))
                    
        return []

    def dfs_search(self, start_pos, goal_pos, walls, grid_size):
        if start_pos == goal_pos:
            return []
            
        frontier = [(start_pos, [])]
        reached = set()
        
        while frontier:
            state, path = frontier.pop()
            
            if state == goal_pos:
                return path
                
            if state not in reached:
                reached.add(state)
                
                for action, next_state in self._get_successors(state, walls, grid_size):
                    if next_state not in reached:
                        frontier.append((next_state, path + [action]))
                        
        return []

    def ucs_search(self, start_pos, goal_pos, walls, grid_size):
        if start_pos == goal_pos:
            return []
            
        # heapq of (cost, state, path)
        frontier = [(0, start_pos, [])]
        reached = {}
        
        while frontier:
            cost, state, path = heapq.heappop(frontier)
            
            if state == goal_pos:
                return path
                
            if state in reached and reached[state] <= cost:
                continue
            reached[state] = cost
                
            for action, next_state in self._get_successors(state, walls, grid_size):
                new_cost = cost + 1
                if next_state not in reached or new_cost < reached[next_state]:
                    heapq.heappush(frontier, (new_cost, next_state, path + [action]))
                    
    def astar_search(self, start_pos, goal_pos, walls, grid_size, heuristic_type='manhattan'):
        if start_pos == goal_pos:
            return []

        # Choose heuristic function
        if heuristic_type == 'manhattan':
            h_func = self.manhattan_distance
        elif heuristic_type == 'euclidean':
            h_func = self.euclidean_distance
        else:
            h_func = self.manhattan_distance

        # Priority queue tuple format: (f_cost, g_cost, current_pos, path_taken)
        start_h = h_func(start_pos, goal_pos)
        frontier = [(start_h, 0, start_pos, [])]
        reached_states = set()

        while frontier:
            f_cost, g_cost, current_pos, path_taken = heapq.heappop(frontier)

            if current_pos == goal_pos:
                return path_taken

            if current_pos in reached_states:
                continue
            reached_states.add(current_pos)

            for action, next_state in self._get_successors(current_pos, walls, grid_size):
                # Step 3.2: Validating Feasibility in A*
                self.kb.clear_facts()
                # Feed percepts for the specific tile here (mock example below)
                # self.kb.tell_fact('TargetVisible')
                # self.kb.tell_fact('HasDust')
                # self.kb.tell_fact('BloodseekerMissing')
                
                self.kb.forward_chain()
                if 'Retreat' in self.kb.facts:
                    continue  # Mark tile as Infeasible and skip it
                
                if next_state not in reached_states:
                    g_new = g_cost + 1
                    h_new = h_func(next_state, goal_pos)
                    f_new = g_new + h_new
                    heapq.heappush(frontier, (f_new, g_new, next_state, path_taken + [action]))

        return []

    def sense_and_act(self, percept: dict) -> str:
        if not self.plan:
            agent_pos = percept['agent_pos']
            all_food = percept['all_food']
            walls = percept['walls']
            grid_size = percept['grid_size']
            
            if not all_food:
                return 'suck' # safe no-op when no goals
                
            # Find closest food using Manhattan distance
            closest_food = min(all_food, key=lambda f: abs(f[0] - agent_pos[0]) + abs(f[1] - agent_pos[1]))
            
            if self.active_algo == 'BFS':
                self.plan = self.bfs_search(agent_pos, closest_food, walls, grid_size)
            elif self.active_algo == 'DFS':
                self.plan = self.dfs_search(agent_pos, closest_food, walls, grid_size)
            elif self.active_algo == 'UCS':
                self.plan = self.ucs_search(agent_pos, closest_food, walls, grid_size)
            elif self.active_algo in ['AStar', 'ASTAR']:
                self.plan = self.astar_search(agent_pos, closest_food, walls, grid_size, heuristic_type='manhattan')
                
        if self.plan:
            return self.plan.pop(0)
            
        return 'suck' # safe no-op if path is empty/unreachable
