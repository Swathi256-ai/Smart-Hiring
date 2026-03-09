from pydantic import BaseModel
from typing import List, Optional

class CandidateName(BaseModel):
    name: str
    confidence: Optional[float] = None

class ExtractRequest(BaseModel):
    files: List[str] = []

class ExtractResponse(BaseModel):
    names: List[str]
    total_count: int
    message: str

