from pydantic import BaseModel
from typing import Optional

class CaseCreate(BaseModel):
    title: str
    client_name: Optional[str] = None
    category: Optional[str] = None
    source_text: Optional[str] = None

class CaseGenerate(BaseModel):
    source_text: str