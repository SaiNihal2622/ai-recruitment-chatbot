# AI Recruitment Assistant

A production-ready AI chatbot system designed for recruitment and hiring workflows.

## Features
- **Conversational Chatbot Interface:** Built with a stunning vanilla JS/HTML/CSS frontend.
- **AI-powered Responses:** Uses LangChain with Google Gemini or OpenRouter APIs for engaging candidate screening.
- **Resume Processing:** Upload resumes (PDF/DOCX) using `pdfplumber` to extract skills and match roles.
- **SQLite Database Memory:** Maintains conversation history and multi-turn state.
- **API Integrations:** Designed to easily plug into HR tools, calendars, and emails.
- **Deployment-ready:** Containerized via Docker.

## System Architecture

```text
User
  ↓
Chat UI (Vanilla JS, HTML, CSS)
  ↓
FastAPI Backend (app.main)
  ↓
Conversation Manager (LangChain Memory / SQLite)
  ↓
LLM API (OpenRouter or Gemini)
  ↓
Recruitment Tools (Resume Parser, Mock APIs)
  ↓
Candidate Database (SQLAlchemy)
```

## Setup Instructions

1. **Clone the repository:**
   ```bash
   git clone <repository_url>
   cd ai-recruitment-chatbot
   ```

2. **Set up Virtual Environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: .\venv\Scripts\activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Add Environment Variables:**
   Rename `.env.example` to `.env` and add your API keys:
   ```env
   GEMINI_API_KEY=your_key_here
   # OR
   OPENROUTER_API_KEY=your_key_here
   ```

5. **Run the Application:**
   ```bash
   uvicorn app.main:app --reload
   ```
   Open `http://localhost:8000` in your browser.

## Deployment Instructions (Railway)

1. Connect your GitHub repository to Railway.
2. Railway will automatically detect the `Dockerfile`.
3. Add the `GEMINI_API_KEY` or `OPENROUTER_API_KEY` to the Environment Variables in the Railway dashboard.
4. Deploy! The frontend will be served at the root URL.
