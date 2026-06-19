"""
main.py — FastAPI backend for StudyMind AI Assistant.
"""

import os
import shutil
import uuid
import json
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from ingestion import ingest_pdf, list_sources
from rag_chain import get_chain, clear_session

load_dotenv()

UPLOAD_DIR = Path("./data/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="StudyMind AI API",
    description="AI-powered study assistant with RAG, quiz generation, summaries, and study planning.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Models ───────────────────────────────────────────────────────────────────

class AskRequest(BaseModel):
    question: str
    session_id: str = "default"
    filename: Optional[str] = None   # if set, restricts answer to this document only

class AskResponse(BaseModel):
    answer: str
    sources: list[dict]
    session_id: str

class SummaryRequest(BaseModel):
    filename: str
    style: str = "comprehensive"   # comprehensive | bullet | flashcard

class QuizRequest(BaseModel):
    filename: str
    num_questions: int = 5
    difficulty: str = "medium"     # easy | medium | hard

class StudyPlanRequest(BaseModel):
    topic: str
    days: int = 7
    hours_per_day: float = 2.0
    goal: str = "exam preparation"


# ── Endpoints ────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {"status": "ok", "message": "StudyMind AI is running", "version": "2.0.0"}


@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")
    save_path = UPLOAD_DIR / file.filename
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    try:
        chunk_count = ingest_pdf(str(save_path))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ingestion failed: {str(e)}")
    return {
        "filename": file.filename,
        "chunk_count": chunk_count,
        "message": f"Successfully ingested '{file.filename}' ({chunk_count} chunks).",
    }


@app.post("/ask", response_model=AskResponse)
def ask_question(body: AskRequest):
    if not body.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    try:
        chain = get_chain(body.session_id, filename=body.filename)
        result = chain.ask(body.question)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"RAG chain error: {str(e)}")
    return AskResponse(answer=result["answer"], sources=result["sources"], session_id=body.session_id)


@app.post("/summarize")
def summarize_document(body: SummaryRequest):
    """Generate a structured summary of an ingested document."""
    style_prompts = {
        "comprehensive": "Create a comprehensive, well-structured summary with main topics, key concepts, important details, and conclusions.",
        "bullet": "Create a concise bullet-point summary with the most important takeaways, organized by topic.",
        "flashcard": "Extract the most important facts, definitions, and concepts as a set of flashcard Q&A pairs (format: Q: ... A: ...).",
    }
    style_instruction = style_prompts.get(body.style, style_prompts["comprehensive"])
    prompt = f"""For the document '{body.filename}' in the knowledge base: {style_instruction}
    
    Be thorough and educational. Structure your response clearly with headers."""
    try:
        chain = get_chain(f"summary_{body.filename}", filename=body.filename)
        result = chain.ask(prompt)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Summary error: {str(e)}")
    return {"filename": body.filename, "style": body.style, "summary": result["answer"], "sources": result["sources"]}


@app.post("/quiz")
def generate_quiz(body: QuizRequest):
    """Generate a multiple-choice quiz from an ingested document."""
    difficulty_desc = {
        "easy": "basic recall and comprehension",
        "medium": "application and analysis of concepts",
        "hard": "synthesis, evaluation, and deep understanding",
    }
    diff = difficulty_desc.get(body.difficulty, "application and analysis of concepts")
    prompt = f"""From the document '{body.filename}', generate exactly {body.num_questions} multiple-choice questions testing {diff}.

Format EACH question EXACTLY like this (use this exact structure):
Q1: [Question text]
A) [Option A]
B) [Option B]
C) [Option C]
D) [Option D]
ANSWER: [Letter]
EXPLANATION: [Brief explanation of why this is correct]

Generate all {body.num_questions} questions following this exact format."""
    try:
        chain = get_chain(f"quiz_{body.filename}_{uuid.uuid4().hex[:8]}", filename=body.filename)
        result = chain.ask(prompt)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Quiz error: {str(e)}")
    return {
        "filename": body.filename,
        "difficulty": body.difficulty,
        "num_questions": body.num_questions,
        "raw_quiz": result["answer"],
        "sources": result["sources"],
    }


@app.post("/study-plan")
def create_study_plan(body: StudyPlanRequest):
    """Generate a personalized study plan based on uploaded documents."""
    sources = list_sources()
    doc_context = ", ".join(sources) if sources else "the uploaded documents"
    prompt = f"""Create a detailed {body.days}-day study plan for: "{body.topic}"
Goal: {body.goal}
Available time: {body.hours_per_day} hours/day
Available materials: {doc_context}

Structure the plan as:
- Day-by-day schedule with specific topics and activities
- Daily time breakdown (reading, practice, review)
- Key milestones and checkpoints
- Tips for each phase
- Final revision strategy

Make it realistic, motivating, and actionable."""
    try:
        chain = get_chain(f"plan_{uuid.uuid4().hex[:8]}")
        result = chain.ask(prompt)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Study plan error: {str(e)}")
    return {
        "topic": body.topic,
        "days": body.days,
        "hours_per_day": body.hours_per_day,
        "goal": body.goal,
        "plan": result["answer"],
        "sources": result["sources"],
    }


@app.delete("/session/{session_id}")
def reset_session(session_id: str):
    clear_session(session_id)
    return {"message": f"Session '{session_id}' cleared."}


@app.get("/sources")
def get_sources():
    try:
        sources = list_sources()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {"sources": sources, "count": len(sources)}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)