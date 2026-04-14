from typing import List, Tuple
from models import Robot, Task, Assignment, Position
import math

def get_dist(p1: Position, p2: Position) -> float:
    return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)

def knapsack(capacity: int, weights: List[int], values: List[float], n: int) -> Tuple[float, List[int]]:
    if capacity <= 0 or n == 0:
        return 0.0, []
        
    dp = [[0.0 for _ in range(capacity + 1)] for _ in range(n + 1)]
    
    for i in range(1, n + 1):
        for w in range(capacity + 1):
            if weights[i-1] <= w:
                dp[i][w] = max(values[i-1] + dp[i-1][w-weights[i-1]], dp[i-1][w])
            else:
                dp[i][w] = dp[i-1][w]
    
    selected_indices = []
    res = dp[n][capacity]
    w = capacity
    for i in range(n, 0, -1):
        if res <= 0:
            break
        if res == dp[i-1][w]:
            continue
        else:
            selected_indices.append(i-1)
            res -= values[i-1]
            w -= weights[i-1]
            
    return dp[n][capacity], selected_indices

def dp_assignment(robots: List[Robot], tasks: List[Task]) -> Tuple[List[Assignment], List[str]]:
    assignments = []
    available_tasks = list(tasks)
    
    for robot in robots:
        if not available_tasks:
            break
            
        n = len(available_tasks)
        # Weight = distance to task + task processing cost
        weights = [int(get_dist(robot.pos, t.pos) + t.cost) for t in available_tasks]
        values = [t.priority for t in available_tasks]
        capacity = int(robot.battery)
        
        _, selected_indices = knapsack(capacity, weights, values, n)
        selected_indices.sort(reverse=True)
        
        # In DP, the robot might take multiple tasks. 
        # For visualization, we'll treat it as a sequence.
        curr_pos = robot.pos
        for idx in selected_indices:
            task = available_tasks.pop(idx)
            assignments.append(Assignment(
                robotId=robot.id,
                taskId=task.id,
                path=[curr_pos, task.pos]
            ))
            curr_pos = task.pos # Robot moves to task
            
    unassigned = [t.id for t in available_tasks]
    return assignments, unassigned
