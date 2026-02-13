from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid


class JobCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: str = Field(..., min_length=10)
    requirements: Optional[str] = None


class JobResponse(BaseModel):
    id: uuid.UUID
    title: str
    description: str
    requirements: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class CandidateResponse(BaseModel):
    id: uuid.UUID
    name: Optional[str]
    email: Optional[str]
    phone: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class ResumeResponse(BaseModel):
    id: uuid.UUID
    candidate_id: uuid.UUID
    file_name: str
    created_at: datetime

    class Config:
        from_attributes = True


class ScreeningRequestCreate(BaseModel):
    job_id: uuid.UUID
    resume_ids: Optional[List[uuid.UUID]] = None
    idempotency_key: Optional[str] = None


class ScreeningRequestResponse(BaseModel):
    id: uuid.UUID
    job_id: uuid.UUID
    status: str
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class ScoreDetails(BaseModel):
    overall: float
    technical: float
    experience: float
    education: float
    skills_match: float


class CandidateInfo(BaseModel):
    id: str
    name: Optional[str]
    email: Optional[str]
    phone: Optional[str]


class ScreeningResultResponse(BaseModel):
    id: str
    candidate: CandidateInfo
    resume_id: str
    scores: ScoreDetails
    strengths: str
    weaknesses: str
    reasoning: str
    created_at: str


class ScreeningResultsResponse(BaseModel):
    request_id: uuid.UUID
    job_id: uuid.UUID
    status: str
    total_candidates: int
    results: List[ScreeningResultResponse]


class SemanticSearchRequest(BaseModel):
    query: str = Field(..., min_length=10)
    limit: int = Field(default=10, ge=1, le=50)


class SemanticSearchResult(BaseModel):
    resume_id: str
    similarity_score: float
    candidate_name: Optional[str]
    preview: str


class HealthResponse(BaseModel):
    status: str
    services: Dict[str, str]
    timestamp: datetime
