import operator
from typing import List, Optional, Literal, Annotated, TypedDict
from pydantic import BaseModel, Field


class Task(BaseModel):
    id: int
    title: str
    goal: str = Field(
        ...,
        description="One sentence describing what the reader should understand after this section."
    )
    bullets: List[str] = Field(
        ...,
        description="3 to 5 concrete, non-overlapping sub-points to cover in this section."
    )
    target_words: int = Field(default=250, description="Target word count for this section.")
    section_type: Literal["intro", "core", "examples", "checklist", "conclusion"] = "core"


class Plan(BaseModel):
    blog_title: str
    audience: str = Field(default="Developers and ML engineers")
    tone: str = Field(default="Clear, technical, and practical")
    tasks: List[Task]


class State(TypedDict):
    topic: str
    plan: Optional[Plan]
    sections: Annotated[List[str], operator.add]
    final: str
