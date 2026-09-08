import os
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")


if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY not found in .env file")

# Database settings — session/message persistence
DATABASE_URL = os.getenv(
    "DATABASE_URL", "postgresql://quetzal:quetzal@localhost:5432/quetzal"
)

# CORS — comma-separated list of allowed frontend origins
ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:5173").split(",")

# Embedding settings
EMBEDDING_MODEL = "text-embedding-3-small"

# ChromaDB settings
UPLOAD_DIR = "data/uploads"
CHROMA_DIR = "chroma_db"

# Chunking settings
CHUNK_SIZE = 500
CHUNK_OVERLAP = 75
