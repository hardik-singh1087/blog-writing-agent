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
    requires_research: bool = False
    requires_citation: bool = False
    requires_code: bool = False


class Plan(BaseModel):
    blog_title: str
    audience: str = Field(default="Developers and ML engineers")
    tone: str = Field(default="Clear, technical, and practical")
    tasks: List[Task]


class RouterDecision(BaseModel):
    needs_research: bool
    mode: Literal["closed_book", "hybrid", "open_book"]
    queries: List[str] = Field(default_factory=list)


class EvidenceItem(BaseModel):
    title: str
    url: str
    published_at: Optional[str] = None
    snippet: str
    source: Optional[str] = None


class EvidencePack(BaseModel):
    items: List[EvidenceItem] = Field(default_factory=list)


class ImageSpec(BaseModel):
    placeholder: str = Field(..., description="Exact placeholder text placed in markdown, e.g. [[IMAGE_1]].")
    filename: str = Field(..., description="Clean snake_case filename ending in .png, e.g. architecture_flow.png")
    prompt: str = Field(..., description="Detailed visual prompt for generating a clean technical diagram.")


class GlobalImagePlan(BaseModel):
    md_with_placeholders: str
    images: List[ImageSpec] = Field(default_factory=list)


class State(TypedDict):
    topic: str
    mode: str
    needs_research: bool
    queries: List[str]
    evidence: List[EvidenceItem]
    plan: Optional[Plan]
    sections: Annotated[List[str], operator.add]
    merged_md: str
    md_with_placeholders: str
    image_specs: List[ImageSpec]
    final: str
