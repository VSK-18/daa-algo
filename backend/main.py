from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from models import AssignmentRequest, AssignmentResponse
from algorithms.greedy import greedy_assignment
from algorithms.dp_knapsack import dp_assignment
from algorithms.branch_and_bound import bnb_assignment
from algorithms.divide_and_conquer import dnc_assignment
import time

app = FastAPI(title="Swarm Robot Task Allocation API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/greedy-assign", response_model=AssignmentResponse)
async def greedy_endpoint(req: AssignmentRequest):
    start_time = time.time()
    assignments, unassigned = greedy_assignment(req.robots, req.tasks)
    duration = (time.time() - start_time) * 1000 # ms
    
    return {
        "assignments": assignments,
        "unassignedTasks": unassigned,
        "stats": {
            "executionTimeMs": duration,
            "tasksCompleted": len(assignments),
            "totalCost": sum(dists(a) for a in assignments)
        }
    }

@app.post("/dp-optimize", response_model=AssignmentResponse)
async def dp_endpoint(req: AssignmentRequest):
    start_time = time.time()
    assignments, unassigned = dp_assignment(req.robots, req.tasks)
    duration = (time.time() - start_time) * 1000
    
    return {
        "assignments": assignments,
        "unassignedTasks": unassigned,
        "stats": {
            "executionTimeMs": duration,
            "tasksCompleted": len(assignments),
            "totalCost": sum(dists(a) for a in assignments)
        }
    }

@app.post("/bnb-optimize", response_model=AssignmentResponse)
async def bnb_endpoint(req: AssignmentRequest):
    start_time = time.time()
    assignments, unassigned = bnb_assignment(req.robots, req.tasks)
    duration = (time.time() - start_time) * 1000
    
    return {
        "assignments": assignments,
        "unassignedTasks": unassigned,
        "stats": {
            "executionTimeMs": duration,
            "tasksCompleted": len(assignments),
            "totalCost": sum(dists(a) for a in assignments)
        }
    }

@app.post("/divide-region", response_model=AssignmentResponse)
async def divide_endpoint(req: AssignmentRequest):
    start_time = time.time()
    assignments, unassigned = dnc_assignment(req.robots, req.tasks)
    duration = (time.time() - start_time) * 1000
    
    return {
        "assignments": assignments,
        "unassignedTasks": unassigned,
        "stats": {
            "executionTimeMs": duration,
            "tasksCompleted": len(assignments),
            "totalCost": sum(dists(a) for a in assignments)
        }
    }

def dists(assignment):
    import math
    p1 = assignment.path[0]
    p2 = assignment.path[1]
    return math.sqrt((p1.x - p2.x)**2 + (p1.y - p2.y)**2)
