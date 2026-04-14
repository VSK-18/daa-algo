from pydantic import BaseModel
from typing import List, Tuple, Dict

class Position(BaseModel):
    x: float
    y: float

class Robot(BaseModel):
    id: str
    pos: Position
    battery: float = 100.0  # Max capacity
    capacity: float = 100.0

class Task(BaseModel):
    id: str
    pos: Position
    priority: float  # Value/Weight
    cost: float = 10.0  # Cost to perform task (battery)

class AssignmentRequest(BaseModel):
    robots: List[Robot]
    tasks: List[Task]

class Assignment(BaseModel):
    robotId: str
    taskId: str
    path: List[Position]

class AssignmentResponse(BaseModel):
    assignments: List[Assignment]
    unassignedTasks: List[str]
    stats: Dict[str, float]
