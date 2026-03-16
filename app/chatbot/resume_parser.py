import pdfplumber
import io
from app.chatbot.engine import get_llm
from langchain_core.messages import SystemMessage, HumanMessage

def extract_text_from_pdf(file_bytes):
    text = ""
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"Error extracting PDF text: {e}")
    return text

def parse_and_summarize(file_obj) -> str:
    file_bytes = file_obj.read()
    raw_text = extract_text_from_pdf(file_bytes)
    
    if not raw_text.strip():
        return "Could not extract text from the provided document."
        
    system_prompt = "You are an expert HR recruiter. Summarize the following resume text. Extract the candidate's name, email, years of experience, and top 5 key skills. Format the output as a concise bulleted list."
    
    try:
        llm = get_llm()
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=raw_text[:8000]) # Truncate to avoid context limits
        ]
        response = llm.invoke(messages)
        return response.content
    except Exception as e:
        return f"Error analyzing resume: {str(e)}"
