import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY not found in .env file")

# Embedding settings
EMBEDDING_MODEL = "text-embedding-3-small"

# ChromaDB settings
UPLOAD_DIR = "data/uploads"
CHROMA_DIR = "chroma_db"

# Chunking settings
CHUNK_SIZE = 500
CHUNK_OVERLAP = 75
