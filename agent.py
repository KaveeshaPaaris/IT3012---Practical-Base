# agent.py
from collections import deque
import heapq
import random

from visual_grid_game import SimpleReflexAgent, ModelBasedAgent

class SearchAgent:
    """A search agent that plans offline using BFS, DFS, or UCS."""

    def __init__(self):
        self.plan = []
        self.active_algo = 'BFS'
        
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
                
        if self.plan:
            return self.plan.pop(0)
            
        return 'suck' # safe no-op if path is empty/unreachable
