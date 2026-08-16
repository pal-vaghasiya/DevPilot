from pydantic import BaseModel, HttpUrl
from typing import Optional, List
from datetime import datetime


# --- Repository Schemas ---

class RepoCreate(BaseModel):
    url: str


class RepoResponse(BaseModel):
    id: int
    name: str
    url: str
    status: str
    error_message: Optional[str] = None
    file_count: int
    chunk_count: int
    created_at: datetime

    class Config:
        from_attributes = True


# --- Chat Schemas ---

class ChatRequest(BaseModel):
    question: str
    repo_id: int
    mode: str = "general"  # general, explain, debug, document, test


class SourceChunk(BaseModel):
    file_path: str
    start_line: int
    end_line: int
    content: str
    language: Optional[str] = None


class ChatResponse(BaseModel):
    answer: str
    sources: List[SourceChunk]
    model: str


# --- Health Schemas ---

class HealthResponse(BaseModel):
    status: str
    database: str
    vector_store: str
