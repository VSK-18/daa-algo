import math
from typing import List, Tuple
from models import Robot, Task, Assignment, Position

def get_dist(p1: Position, p2: Position) -> float:
    return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)

class TSPBnB:
    def __init__(self, positions: List[Position]):
        self.positions = positions
        self.n = len(positions)
        self.min_cost = float('inf')
        self.best_path = []
        self.adj = [[get_dist(positions[i], positions[j]) for j in range(self.n)] for i in range(self.n)]

    def solve(self):
        if self.n <= 1:
            return 0, [0] if self.n == 1 else []
            
        curr_path = [-1] * (self.n + 1)
        curr_bound = 0
        visited = [False] * self.n

        # Calculate initial bound
        for i in range(self.n):
            curr_bound += (self.first_min(i) + self.second_min(i))
        
        curr_bound = math.ceil(curr_bound / 2)
        
        visited[0] = True
        curr_path[0] = 0
        
        self.tsp_rec(curr_bound, 0, 1, curr_path, visited)
        return self.min_cost, self.best_path

    def first_min(self, i):
        res = float('inf')
        for k in range(self.n):
            if i != k and self.adj[i][k] < res:
                res = self.adj[i][k]
        return res if res != float('inf') else 0

    def second_min(self, i):
        first, second = float('inf'), float('inf')
        for j in range(self.n):
            if i == j: continue
            if self.adj[i][j] <= first:
                second = first
                first = self.adj[i][j]
            elif self.adj[i][j] <= second and self.adj[i][j] != first:
                second = self.adj[i][j]
        return second if second != float('inf') else 0

    def tsp_rec(self, curr_bound, curr_weight, level, curr_path, visited):
        if level == self.n:
            # TSP cycle: return to start
            res = curr_weight + self.adj[curr_path[level - 1]][curr_path[0]]
            if res < self.min_cost:
                self.best_path = list(curr_path)
                self.best_path[self.n] = curr_path[0] # Close cycle
                self.min_cost = res
            return

        for i in range(self.n):
            if self.adj[curr_path[level - 1]][i] != 0 and not visited[i]:
                temp = curr_bound
                curr_weight += self.adj[curr_path[level - 1]][i]

                if level == 1:
                    curr_bound -= ((self.first_min(curr_path[level - 1]) + self.first_min(i)) / 2)
                else:
                    curr_bound -= ((self.second_min(curr_path[level - 1]) + self.first_min(i)) / 2)

                if curr_bound + curr_weight < self.min_cost:
                    curr_path[level] = i
                    visited[i] = True
                    self.tsp_rec(curr_bound, curr_weight, level + 1, curr_path, visited)

                curr_weight -= self.adj[curr_path[level - 1]][i]
                curr_bound = temp
                visited[i] = False

def bnb_assignment(robots: List[Robot], tasks: List[Task]) -> Tuple[List[Assignment], List[str]]:
    if not robots or not tasks:
        return [], [t.id for t in tasks]
    
    # Use first robot to demonstrate optimal task sequencing
    first_robot = robots[0]
    
    # Limit number of tasks for B&B to prevent exponential explosion in a live demo
    # Usually N=10 is fine for this implementation.
    demo_tasks = tasks[:8] 
    remaining_tasks = tasks[8:]
    
    positions = [first_robot.pos] + [t.pos for t in demo_tasks]
    solver = TSPBnB(positions)
    cost, best_path = solver.solve()
    
    assignments = []
    # best_path includes start robot and tasks. 
    # Skip the very last return to start for linear assignment demo if preferred, 
    # but standards say cycle. Let's do the segments.
    for i in range(1, len(best_path)):
        u_idx = best_path[i-1]
        v_idx = best_path[i]
        
        if u_idx == -1 or v_idx == -1: continue
        if v_idx == 0 and i == len(best_path) - 1: continue # Don't always need return trip in allocation
        
        task = demo_tasks[v_idx - 1]
        assignments.append(Assignment(
            robotId=first_robot.id,
            taskId=task.id,
            path=[positions[u_idx], positions[v_idx]]
        ))
        
    unassigned = [t.id for t in remaining_tasks]
    return assignments, unassigned
