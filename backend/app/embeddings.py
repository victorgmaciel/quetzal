import random
from typing import List
from app.config import EMBEDDING_MODEL

# Toggle this to False once you have OpenAI billing set up and want real embeddings
USE_MOCK_EMBEDDINGS = False

EMBEDDING_DIMENSIONS = 1536  # matches text-embedding-3-small's output size


def get_mock_embedding() -> List[float]:
    """
    Generates a fake embedding vector of the correct dimensionality.
    Used to test the pipeline without hitting the OpenAI API.
    """
    return [random.uniform(-1, 1) for _ in range(EMBEDDING_DIMENSIONS)]


def get_real_embedding(text: str) -> List[float]:
    """
    Calls OpenAI's embeddings API to get a real embedding vector.
    """
    from openai import OpenAI

    client = OpenAI()  # reads OPENAI_API_KEY from env automatically

    response = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text,
    )
    return response.data[0].embedding


def embed_text(text: str) -> List[float]:
    """
    Single entry point — routes to mock or real embedding based on the flag above.
    """
    if USE_MOCK_EMBEDDINGS:
        return get_mock_embedding()
    return get_real_embedding(text)


def embed_chunks(chunks: List[dict]) -> List[dict]:
    """
    Takes chunks from process_document() and attaches an 'embedding' field to each.
    """
    for chunk in chunks:
        chunk["embedding"] = embed_text(chunk["text"])
    return chunks
