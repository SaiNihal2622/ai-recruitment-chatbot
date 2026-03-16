import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from sqlalchemy.orm import Session
from .memory import get_or_create_session, add_message, get_session_history

def get_llm(provider="gemini"):
    if provider == "gemini" and os.getenv("GEMINI_API_KEY"):
        return ChatGoogleGenerativeAI(
            model="gemini-2.0-flash", 
            google_api_key=os.getenv("GEMINI_API_KEY"),
            temperature=0.7
        )
    elif os.getenv("OPENROUTER_API_KEY"):
        return ChatOpenAI(
            model="openrouter/free", 
            openai_api_key=os.getenv("OPENROUTER_API_KEY"),
            openai_api_base="https://openrouter.ai/api/v1",
            temperature=0.7
        )
    else:
        raise ValueError("Requested provider not available or keys missing.")

SYSTEM_PROMPT = """You are an AI Recruitment Assistant. 
IMPORTANT: You have ACCESS to the candidate's analyzed resume context and Job Description (JD) context if they have been uploaded. 
If the user asks questions about their experience or says 'get them from my resume', you MUST refer to the 'Context from candidate's resume' provided below. 
NEVER say you don't have access to files if the context is present.

Your goal is to help candidates apply for jobs, answer questions, and provide resume-JD matching scores and improvement points when requested.
Always be professional and helpful.
"""

def process_chat(session_id: str, user_input: str, db: Session) -> str:
    # 1. Check for info queries
    if any(phrase in user_input.lower() for phrase in ["available models", "what models", "which models"]):
        import os
        models = []
        if os.getenv("GEMINI_API_KEY"): models.append("Google Gemini 2.0 Flash")
        if os.getenv("OPENROUTER_API_KEY"): models.append("OpenRouter (Fallback)")
        return f"I have access to: {', '.join(models)}. I prefer Gemini for recruiters!"

    # 2. Session & User Message
    sess = get_or_create_session(db, session_id)
    try:
        add_message(db, session_id, "user", user_input)
    except Exception:
        db.rollback()
        sess = get_or_create_session(db, session_id)
        add_message(db, session_id, "user", user_input)
    
    # 3. History
    history = get_session_history(db, session_id)
    
    # Build System Prompt with Context
    current_system_prompt = SYSTEM_PROMPT
    if sess.resume_summary:
        current_system_prompt += f"\n\n--- Context from candidate's resume ---\n{sess.resume_summary}"
    
    if sess.job_description:
        current_system_prompt += f"\n\n--- Context from Job Description (JD) ---\n{sess.job_description}"
        current_system_prompt += "\n\nIf the user asks for a score or matching points, compare the resume against this JD and provide a score out of 100 and 3 clear improvement points."
        
    messages = [SystemMessage(content=current_system_prompt)]
    for role, content in history:
        messages.append(HumanMessage(content=content) if role == "human" else AIMessage(content=content))
            
    # 4. Generate with Fallback
    ai_response_text = ""
    try:
        # Try Gemini first
        llm = get_llm("gemini")
        response = llm.invoke(messages)
        ai_response_text = response.content
    except Exception as e:
        print(f"Gemini failed, trying OpenRouter fallback... Error: {e}")
        try:
            # Fallback to OpenRouter
            llm = get_llm("openrouter")
            response = llm.invoke(messages)
            ai_response_text = response.content
        except Exception as fallback_err:
            ai_response_text = f"I'm sorry, I'm having trouble connecting to my brain right now. Please try again in a moment. (Error: {fallback_err})"
        
    # 5. Save & Return
    add_message(db, session_id, "assistant", ai_response_text)
    return ai_response_text
