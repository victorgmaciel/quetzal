from fastapi import Depends, FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.ingestion import process_document
from app.embeddings import embed_chunks, embed_text
from app.generation import generate_answer
from app.vectorstore import store_chunks, query_chunks
from app.config import UPLOAD_DIR, ALLOWED_ORIGINS
from app.db import get_db, init_db
from app.models import ChatSession, Message
import shutil
import os

os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI(title="Quetzal - Document Assistant API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/documents")
async def upload_document(file: UploadFile = File(...)):
    # Save the uploaded file to disk
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # Run it through the pipeline: extract -> chunk -> embed -> store
    chunks = process_document(file_path, file.filename)
    chunks = embed_chunks(chunks)
    store_chunks(chunks)

    return {
        "filename": file.filename,
        "chunks_stored": len(chunks),
    }


@app.post("/sessions")
def create_session(client_id: str, db: Session = Depends(get_db)):
    session = ChatSession(client_id=client_id)
    db.add(session)
    db.commit()
    db.refresh(session)
    return {"id": session.id, "title": session.title, "created_at": session.created_at}


@app.get("/sessions")
def list_sessions(client_id: str, db: Session = Depends(get_db)):
    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.client_id == client_id)
        .order_by(desc(ChatSession.created_at))
        .all()
    )
    return [
        {"id": s.id, "title": s.title, "created_at": s.created_at} for s in sessions
    ]


@app.get("/sessions/{session_id}/messages")
def get_session_messages(session_id: str, db: Session = Depends(get_db)):
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")

    messages = (
        db.query(Message)
        .filter(Message.session_id == session_id)
        .order_by(Message.created_at)
        .all()
    )
    return [
        {
            "role": m.role,
            "text": m.text,
            "sources": m.sources,
            "created_at": m.created_at,
        }
        for m in messages
    ]


@app.post("/query")
async def query(question: str, session_id: str, db: Session = Depends(get_db)):
    session = db.query(ChatSession).filter(ChatSession.id == session_id).first()
    if session is None:
        raise HTTPException(status_code=404, detail="Session not found")

    query_embedding = embed_text(question)
    results = query_chunks(query_embedding, top_k=3)

    matches = results["documents"][0]
    sources = results["metadatas"][0]
    distances = results["distances"][0]

    answer = generate_answer(question, matches, sources)

    db.add(Message(session_id=session_id, role="user", text=question))
    db.add(
        Message(session_id=session_id, role="assistant", text=answer, sources=sources)
    )
    if session.title is None:
        session.title = question[:80]
    db.commit()

    return {
        "question": question,
        "answer": answer,
        "matches": matches,
        "sources": sources,
        "distances": distances,
    }
