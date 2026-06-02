from pydantic import BaseModel, Field
from typing import Optional


class SessionStartResponse(BaseModel):
    thread_id: str


class ConsultationStartRequest(BaseModel):
    patient_case: str = Field(..., min_length=3)
    thread_id: Optional[str] = None


class ConsultationResumeRequest(BaseModel):
    thread_id: str
    role: str = Field(..., description="patient ou physician")
    content: str = Field(..., min_length=1)
