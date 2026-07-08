import tiktoken
from pypdf import PdfReader
from typing import List, Dict
from app.config import CHUNK_SIZE, CHUNK_OVERLAP, EMBEDDING_MODEL

# tiktoken encoder — used to count tokens accurately (not just characters/words)
encoding = tiktoken.encoding_for_model("gpt-4o")


def extract_text_by_page(file_path: str) -> List[Dict]:
    """
    Reads a PDF and returns a list of {page_number, text} dicts.
    """
    reader = PdfReader(file_path)
    pages = []
    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        if text and text.strip():
            pages.append({"page_number": i + 1, "text": text})
    return pages


def chunk_text(
    text: str, chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP
) -> List[str]:
    """
    Splits text into overlapping chunks based on token count.
    """
    tokens = encoding.encode(text)
    chunks = []
    start = 0

    while start < len(tokens):
        end = start + chunk_size
        chunk_tokens = tokens[start:end]
        chunk_str = encoding.decode(chunk_tokens)
        chunks.append(chunk_str)

        # move the window forward, leaving `overlap` tokens behind for context continuity
        start += chunk_size - overlap

    return chunks


def process_document(file_path: str, source_filename: str) -> List[Dict]:
    """
    Full pipeline: extract text per page, chunk each page, and attach metadata.
    Returns a list of chunk objects ready for embedding.
    """
    pages = extract_text_by_page(file_path)
    all_chunks = []

    for page in pages:
        page_chunks = chunk_text(page["text"])
        for idx, chunk_str in enumerate(page_chunks):
            all_chunks.append(
                {
                    "text": chunk_str,
                    "source_filename": source_filename,
                    "page_number": page["page_number"],
                    "chunk_index": idx,
                }
            )

    return all_chunks
