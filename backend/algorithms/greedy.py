import math
from typing import List, Tuple
from models import Robot, Task, Assignment, Position

def get_distance(p1: Position, p2: Position) -> float:
    return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)

def greedy_assignment(robots: List[Robot], tasks: List[Task]) -> Tuple[List[Assignment], List[str]]:
    assignments = []
    available_tasks = list(tasks)
    
    # Sort robots so we can distribute tasks (or just iterate)
    for robot in robots:
        if not available_tasks:
            break
            
        # Find nearest task
        nearest_task = min(available_tasks, key=lambda t: get_distance(robot.pos, t.pos))
        
        assignments.append(Assignment(
            robotId=robot.id,
            taskId=nearest_task.id,
            path=[robot.pos, nearest_task.pos]
        ))
        
        available_tasks.remove(nearest_task)
    
    unassigned = [t.id for t in available_tasks]
    return assignments, unassigned
