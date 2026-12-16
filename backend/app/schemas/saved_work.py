from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class MessageInput(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1, max_length=12000)


class ConversationCreate(BaseModel):
    title: str = Field(default="New chat", min_length=1, max_length=200)


class ConversationItem(BaseModel):
    conversation_id: str
    title: str
    created_at: datetime
    updated_at: datetime


class ConversationDetail(ConversationItem):
    messages: list[dict]


class MessageCreate(BaseModel):
    messages: list[MessageInput] = Field(min_length=1, max_length=30)


class NoteCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    note_type: str = Field(default="study", pattern="^(study|summary|revision|flashcards|quiz)$")
    content: str = Field(min_length=1, max_length=50000)
    document_id: str | None = None


class NoteItem(BaseModel):
    note_id: str
    title: str
    note_type: str
    content: str
    document_id: str | None
    created_at: datetime
