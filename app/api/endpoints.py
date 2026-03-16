from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from app.database.core import get_db
from app.api.schemas import ChatRequest, ChatResponse, JDRequest
import uuid

router = APIRouter()

@router.get("/health")
def health_check():
    return {
        "status": "ok", 
        "service": "AI Recruitment Assistant",
        "version": "1.0.5",  # Incremented to verify deployment
        "db_initialized": True
    }

@router.get("/init-db")
def init_db():
    from app.database.core import init_db_schema
    init_db_schema()
    return {"status": "success", "message": "Database tables initialized."}

@router.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest, db: Session = Depends(get_db)):
    try:
        session_id = request.session_id or str(uuid.uuid4())
        user_message = request.message
        
        from app.chatbot.engine import process_chat
        bot_response = process_chat(session_id, user_message, db)
        
        return ChatResponse(
            response=bot_response,
            session_id=session_id
        )
    except Exception as e:
        import traceback
        print(f"Error in chat_endpoint: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/upload")
def upload_resume(file: UploadFile = File(...), session_id: str = None, db: Session = Depends(get_db)):
    try:
        if not file.filename.endswith(('.pdf', '.docx')):
            raise HTTPException(status_code=400, detail="Only PDF or DOCX files are allowed.")
        
        from app.chatbot.resume_parser import parse_and_summarize
        summary = parse_and_summarize(file.file)
        
        # Ensure we have a session_id to tie the resume to
        if not session_id:
            session_id = str(uuid.uuid4())
            
        from app.chatbot.memory import get_or_create_session
        sess = get_or_create_session(db, session_id)
        sess.resume_summary = summary
        db.commit()
        
        return {
            "status": "success", 
            "filename": file.filename, 
            "message": "Resume uploaded successfully.", 
            "summary": summary,
            "session_id": session_id
        }
    except Exception as e:
        import traceback
        print(f"Error in upload_resume: {str(e)}")
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/job-description")
def save_jd(request: JDRequest, db: Session = Depends(get_db)):
    try:
        from app.chatbot.memory import get_or_create_session
        sess = get_or_create_session(db, request.session_id)
        sess.job_description = request.jd_text
        db.commit()
        return {"status": "success", "message": "Job description saved successfully."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
