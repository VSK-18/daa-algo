from typing import List, Tuple
from models import Robot, Task, Assignment, Position
import math

def get_dist(p1: Position, p2: Position) -> float:
    return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)

def solve_recursive(robots: List[Robot], tasks: List[Task], bounds: Tuple[float, float, float, float]) -> List[Assignment]:
    """
    bounds: (min_x, max_x, min_y, max_y)
    """
    if not robots or not tasks:
        return []
        
    # If small number of agents, solve greedily
    if len(robots) <= 1 or len(tasks) <= 1:
        # Simple assignment
        assignments = []
        avail_tasks = list(tasks)
        for r in robots:
            if not avail_tasks: break
            nearest = min(avail_tasks, key=lambda t: get_dist(r.pos, t.pos))
            assignments.append(Assignment(
                robotId=r.id,
                taskId=nearest.id,
                path=[r.pos, nearest.pos]
            ))
            avail_tasks.remove(nearest)
        return assignments

    # Divide the region
    min_x, max_x, min_y, max_y = bounds
    mid_x = (min_x + max_x) / 2
    mid_y = (min_y + max_y) / 2
    
    # Simple split: Vertical if wider, Horizontal if taller
    is_vertical = (max_x - min_x) > (max_y - min_y)
    
    if is_vertical:
        r1 = [r for r in robots if r.pos.x <= mid_x]
        r2 = [r for r in robots if r.pos.x > mid_x]
        t1 = [t for t in tasks if t.pos.x <= mid_x]
        t2 = [t for t in tasks if t.pos.x > mid_x]
        
        # Handle cases where all robots/tasks end up in one side
        if not r1 or not r2 or not t1 or not t2:
            # Fallback: if we can't split both robots and tasks into groups,
            # just solve greedily for this specific sub-region
            assignments = []
            avail_tasks = list(tasks)
            for r in robots:
                if not avail_tasks: break
                nearest = min(avail_tasks, key=lambda t: get_dist(r.pos, t.pos))
                assignments.append(Assignment(
                    robotId=r.id,
                    taskId=nearest.id,
                    path=[r.pos, nearest.pos]
                ))
                avail_tasks.remove(nearest)
            return assignments
            
        return solve_recursive(r1, t1, (min_x, mid_x, min_y, max_y)) + \
               solve_recursive(r2, t2, (mid_x, max_x, min_y, max_y))
    else:
        r1 = [r for r in robots if r.pos.y <= mid_y]
        r2 = [r for r in robots if r.pos.y > mid_y]
        t1 = [t for t in tasks if t.pos.y <= mid_y]
        t2 = [t for t in tasks if t.pos.y > mid_y]
        
        if not r1 or not r2 or not t1 or not t2:
            # Fallback: solve greedily for this specific sub-region
            assignments = []
            avail_tasks = list(tasks)
            for r in robots:
                if not avail_tasks: break
                nearest = min(avail_tasks, key=lambda t: get_dist(r.pos, t.pos))
                assignments.append(Assignment(
                    robotId=r.id,
                    taskId=nearest.id,
                    path=[r.pos, nearest.pos]
                ))
                avail_tasks.remove(nearest)
            return assignments
            
        return solve_recursive(r1, t1, (min_x, max_x, min_y, mid_y)) + \
               solve_recursive(r2, t2, (min_x, max_x, mid_y, max_y))

def dnc_assignment(robots: List[Robot], tasks: List[Task]) -> Tuple[List[Assignment], List[str]]:
    if not robots or not tasks:
        return [], [t.id for t in tasks]
        
    all_x = [r.pos.x for r in robots] + [t.pos.x for t in tasks]
    all_y = [r.pos.y for r in robots] + [t.pos.y for t in tasks]
    bounds = (min(all_x), max(all_x), min(all_y), max(all_y))
    
    assignments = solve_recursive(robots, tasks, bounds)
    
    assigned_task_ids = {a.taskId for a in assignments}
    unassigned = [t.id for t in tasks if t.id not in assigned_task_ids]
    
    return assignments, unassigned
