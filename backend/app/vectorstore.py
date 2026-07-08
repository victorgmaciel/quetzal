import chromadb
from app.config import CHROMA_DIR

# Persistent client — writes to disk so data survives between runs
client = chromadb.PersistentClient(path=CHROMA_DIR)

# get_or_create so re-running this doesn't error if the collection already exists
collection = client.get_or_create_collection(name="course_documents")


def store_chunks(chunks: list[dict]) -> None:
    """
    Stores embedded chunks into ChromaDB.
    Each chunk must already have: text, embedding, source_filename, page_number, chunk_index.
    """
    ids = []
    embeddings = []
    documents = []
    metadatas = []

    for chunk in chunks:
        # Chroma needs a unique string ID per entry
        chunk_id = f"{chunk['source_filename']}_p{chunk['page_number']}_c{chunk['chunk_index']}"
        ids.append(chunk_id)
        embeddings.append(chunk["embedding"])
        documents.append(chunk["text"])
        metadatas.append(
            {
                "source_filename": chunk["source_filename"],
                "page_number": chunk["page_number"],
                "chunk_index": chunk["chunk_index"],
            }
        )

    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=documents,
        metadatas=metadatas,
    )


def query_chunks(query_embedding: list[float], top_k: int = 3) -> dict:
    """
    Runs a similarity search against stored chunks.
    """
    return collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
    )
