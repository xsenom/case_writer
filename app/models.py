from typing import Optional
from sqlmodel import SQLModel, Field
from datetime import datetime


class Case(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    client_name: Optional[str] = None
    category: Optional[str] = None
    source_text: Optional[str] = None
    extracted_text: Optional[str] = None
    draft_text: Optional[str] = None
    attachments_json: Optional[str] = None
    status: str = "new"
    created_at: datetime = Field(default_factory=datetime.utcnow)