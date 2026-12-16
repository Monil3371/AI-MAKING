from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class DocumentUploadResponse(BaseModel):
    document_id: str
    filename: str
    status: str
    page_count: int
    pages_without_text: List[int]
    credits_used: int


class DocumentListItem(BaseModel):
    document_id: str = Field(validation_alias="public_id")
    filename: str
    status: str
    page_count: int
    size_bytes: int
    created_at: datetime

    model_config = {"from_attributes": True, "populate_by_name": True}


class DocumentStatusResponse(BaseModel):
    document_id: str
    filename: str
    status: str
    page_count: int
    pages_without_text: List[int]


class DocumentQuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=4000)


class DocumentCitation(BaseModel):
    page_number: int


class DocumentAnswerResponse(BaseModel):
    answer: str
    citations: List[DocumentCitation]
    model: str
    credits_used: int


class DocumentNotesRequest(BaseModel):
    note_type: str = Field(default="study", pattern="^(study|summary|revision|flashcards|quiz)$")
    instructions: Optional[str] = Field(default=None, max_length=1000)


class DocumentNotesResponse(BaseModel):
    notes: str
    citations: List[DocumentCitation]
    model: str
    credits_used: int
