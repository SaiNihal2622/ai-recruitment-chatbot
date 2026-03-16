from sqlalchemy.orm import Session
from app.database.models import ChatSession, ChatMessage
import uuid

def get_or_create_session(db: Session, session_id: str):
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if not session:
        session = ChatSession(id=session_id)
        db.add(session)
        db.commit()
        db.refresh(session)
    return session

def add_message(db: Session, session_id: str, role: str, content: str):
    msg = ChatMessage(session_id=session_id, role=role, content=content)
    db.add(msg)
    db.commit()

def get_session_history(db: Session, session_id: str):
    messages = db.query(ChatMessage).filter(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at).all()
    # Format for LangChain: list of dicts or tuples
    formatted_history = []
    for msg in messages:
        if msg.role == "user":
            formatted_history.append(("human", msg.content))
        elif msg.role == "assistant":
            formatted_history.append(("ai", msg.content))
    return formatted_history
