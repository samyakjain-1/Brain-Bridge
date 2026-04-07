from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


# --- User ---
class UserCreate(BaseModel):
    name: str
    email: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    created_at: datetime

    class Config:
        from_attributes = True


# --- Person ---
class PersonCreate(BaseModel):
    name: str
    age: Optional[int] = None
    language: str = "en"
    relationship_to_user: Optional[str] = None


class PersonResponse(BaseModel):
    id: int
    user_id: int
    name: str
    age: Optional[int]
    language: str
    relationship_to_user: Optional[str]
    created_at: datetime
    session_count: Optional[int] = 0
    baseline_established: Optional[bool] = False

    class Config:
        from_attributes = True


# --- Session Feature ---
class SessionFeatureResponse(BaseModel):
    feature_name: str
    value: float
    z_score: Optional[float]
    percentile_change: Optional[float]

    class Config:
        from_attributes = True


# --- Insight ---
class InsightResponse(BaseModel):
    id: int
    session_id: int
    status: str
    cws_score: Optional[float]
    what_changed: Optional[str]
    over_window: Optional[str]
    why_matters: Optional[str]
    next_step: Optional[str]
    headline: Optional[str]
    signals_flagged: Optional[List[str]]

    class Config:
        from_attributes = True


# --- Session ---
class SessionCreate(BaseModel):
    person_id: int
    prompt_id: Optional[int] = None
    prompt_text: Optional[str] = None
    transcript: Optional[str] = None
    duration: Optional[float] = None
    context_tags: Optional[List[str]] = []
    notes: Optional[str] = None


class SessionResponse(BaseModel):
    id: int
    person_id: int
    prompt_id: Optional[int]
    prompt_text: Optional[str]
    transcript: Optional[str]
    duration: Optional[float]
    context_tags: Optional[List[str]]
    notes: Optional[str]
    recorded_at: datetime
    week_number: Optional[int]
    features: Optional[List[SessionFeatureResponse]] = []
    insight: Optional[InsightResponse] = None

    class Config:
        from_attributes = True


# --- Baseline ---
class BaselineResponse(BaseModel):
    feature_name: str
    mean: float
    std: float
    ewma_value: Optional[float]
    session_count: int

    class Config:
        from_attributes = True


# --- Trend Data ---
class TrendPoint(BaseModel):
    session_id: int
    week_number: Optional[int]
    recorded_at: datetime
    cws_score: Optional[float]
    status: Optional[str]


class TrendResponse(BaseModel):
    person_id: int
    person_name: str
    data_points: List[TrendPoint]
    baselines: List[BaselineResponse]


# --- Report ---
class ReportResponse(BaseModel):
    id: int
    person_id: int
    generated_at: datetime
    period_start: Optional[datetime]
    period_end: Optional[datetime]
    summary_text: Optional[str]

    class Config:
        from_attributes = True
