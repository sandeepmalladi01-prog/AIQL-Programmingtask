from pydantic import BaseModel, HttpUrl
from typing import List, Optional, Literal


# -------- Request --------
class EnrichRequest(BaseModel):
    url: HttpUrl


# -------- Step Results --------
class ScrapeResult(BaseModel):
    final_url: str
    status: int
    title: Optional[str]
    content: str


class ParseResult(BaseModel):
    word_count: int
    language: str
    meta_description: Optional[str]
    outbound_links: List[str]


class ScoreResult(BaseModel):
    score: int
    rationale: str


# -------- Events --------
class Event(BaseModel):
    type: Literal["scrape", "parse", "score", "error", "done"]
    data: Optional[dict] = None
    error: Optional[str] = None


# -------- Job Status --------
class JobStatus(BaseModel):
    job_id: str
    status: Literal["running", "completed", "failed"]
    results: dict