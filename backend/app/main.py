from fastapi import FastAPI, UploadFile, File
from app.ingestion import process_document
from app.embeddings import embed_chunks, embed_text
from app.generation import generate_answer
from app.vectorstore import store_chunks, query_chunks
from app.config import UPLOAD_DIR
import shutil
import os

app = FastAPI(title="Quetzal - Course Assistant API")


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


@app.post("/query")
async def query(question: str):
    query_embedding = embed_text(question)
    results = query_chunks(query_embedding, top_k=3)

    matches = results["documents"][0]
    sources = results["metadatas"][0]
    distances = results["distances"][0]

    answer = generate_answer(question, matches, sources)

    return {
        "question": question,
        "answer": answer,
        "matches": matches,
        "sources": sources,
        "distances": distances,
    }
