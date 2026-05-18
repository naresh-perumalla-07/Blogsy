from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class BlogCreateRequest(BaseModel):
    topic: str = Field(min_length=3, max_length=140)
    language: str = Field(default="English", min_length=2, max_length=40)
    tone: Literal["Professional", "Conversational", "Thought Leadership", "Technical"] = "Professional"
    length: Literal["short", "medium", "long"] = "medium"


class BlogData(BaseModel):
    title: str
    content: str
    summary: str
    reading_time_minutes: int
    topic: str
    language: str
    tone: str
    length: str
    created_at: datetime


class BlogResponse(BaseModel):
    message: str
    data: BlogData


class BlogHistoryItem(BlogData):
    id: str


class BlogHistoryResponse(BaseModel):
    items: list[BlogHistoryItem]
