import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models import User
from app.models.conversation import Conversation, ChatMessageRecord, SavedNote
from app.schemas.saved_work import (
    ConversationCreate, ConversationDetail, ConversationItem,
    MessageCreate, NoteCreate, NoteItem,
)

router = APIRouter(tags=["saved work"])


def _conversation(db: Session, user_id: int, conversation_id: str) -> Conversation:
    item = db.query(Conversation).filter(
        Conversation.public_id == conversation_id,
        Conversation.user_id == user_id,
    ).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return item


@router.post("/conversations", response_model=ConversationItem, status_code=status.HTTP_201_CREATED)
def create_conversation(payload: ConversationCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = Conversation(public_id=str(uuid.uuid4()), user_id=user.id, title=payload.title)
    db.add(item)
    db.commit()
    db.refresh(item)
    return {"conversation_id": item.public_id, "title": item.title, "created_at": item.created_at, "updated_at": item.updated_at}


@router.get("/conversations", response_model=list[ConversationItem])
def list_conversations(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(Conversation).filter(Conversation.user_id == user.id).order_by(Conversation.updated_at.desc()).limit(100).all()
    return [{"conversation_id": x.public_id, "title": x.title, "created_at": x.created_at, "updated_at": x.updated_at} for x in items]


@router.get("/conversations/{conversation_id}", response_model=ConversationDetail)
def get_conversation(conversation_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = _conversation(db, user.id, conversation_id)
    messages = db.query(ChatMessageRecord).filter(ChatMessageRecord.conversation_id == item.id).order_by(ChatMessageRecord.id.asc()).all()
    return {"conversation_id": item.public_id, "title": item.title, "created_at": item.created_at, "updated_at": item.updated_at, "messages": [{"role": m.role, "content": m.content, "created_at": m.created_at} for m in messages]}


@router.post("/conversations/{conversation_id}/messages", status_code=status.HTTP_201_CREATED)
def append_messages(conversation_id: str, payload: MessageCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = _conversation(db, user.id, conversation_id)
    for message in payload.messages:
        db.add(ChatMessageRecord(conversation_id=item.id, role=message.role, content=message.content))
    first_user = next((m.content for m in payload.messages if m.role == "user"), None)
    if item.title == "New chat" and first_user:
        item.title = first_user.strip().replace("\n", " ")[:80] or "New chat"
    item.updated_at = datetime.now(timezone.utc)
    db.commit()
    return {"conversation_id": item.public_id, "saved_messages": len(payload.messages)}


@router.delete("/conversations/{conversation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_conversation(conversation_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    item = _conversation(db, user.id, conversation_id)
    db.query(ChatMessageRecord).filter(ChatMessageRecord.conversation_id == item.id).delete(synchronize_session=False)
    db.delete(item)
    db.commit()
    return None


@router.post("/notes", response_model=NoteItem, status_code=status.HTTP_201_CREATED)
def save_note(payload: NoteCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    if payload.document_id:
        from app.models import Document
        exists = db.query(Document.id).filter(Document.public_id == payload.document_id, Document.user_id == user.id).first()
        if exists is None:
            raise HTTPException(status_code=404, detail="Document not found.")
    note = SavedNote(public_id=str(uuid.uuid4()), user_id=user.id, document_id=payload.document_id, title=payload.title, note_type=payload.note_type, content=payload.content)
    db.add(note)
    db.commit()
    db.refresh(note)
    return {"note_id": note.public_id, "title": note.title, "note_type": note.note_type, "content": note.content, "document_id": note.document_id, "created_at": note.created_at}


@router.get("/notes", response_model=list[NoteItem])
def list_notes(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = db.query(SavedNote).filter(SavedNote.user_id == user.id).order_by(SavedNote.created_at.desc()).limit(200).all()
    return [{"note_id": x.public_id, "title": x.title, "note_type": x.note_type, "content": x.content, "document_id": x.document_id, "created_at": x.created_at} for x in items]


@router.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(note_id: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    note = db.query(SavedNote).filter(SavedNote.public_id == note_id, SavedNote.user_id == user.id).first()
    if note is None:
        raise HTTPException(status_code=404, detail="Note not found.")
    db.delete(note)
    db.commit()
    return None
