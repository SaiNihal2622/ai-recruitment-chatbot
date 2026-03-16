from pydantic import BaseModel
from typing import Optional, List

class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    session_id: str

class CandidateInfo(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    job_role: Optional[str] = None
    skills: Optional[List[str]] = None

class JDRequest(BaseModel):
    jd_text: str
    session_id: str
