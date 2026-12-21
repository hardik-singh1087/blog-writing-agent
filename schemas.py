import operator
from typing import List, Optional, Annotated, TypedDict
from pydantic import BaseModel, Field


class Task(BaseModel):
    id: int
    title: str
    brief: str = Field(..., description="Brief description of what to cover in this section.")


class Plan(BaseModel):
    blog_title: str
    tasks: List[Task]


class State(TypedDict):
    topic: str
    plan: Optional[Plan]
    sections: Annotated[List[str], operator.add]
    final: str
