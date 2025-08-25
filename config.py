# Configuration settings for RAG Document Q&A System

import os
from pathlib import Path

class Config:
    # File handling
    UPLOAD_DIR = "uploads"
    MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB
    ALLOWED_EXTENSIONS = {".pdf"}
    
    # Text processing
    CHUNK_SIZE = 500
    CHUNK_OVERLAP = 50
    MAX_CHUNKS_PER_DOC = 1000
    
    # Embedding configuration
    EMBEDDING_MODEL = "all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION = 384
    
    # Vector database
    VECTOR_DB_TYPE = "faiss"  # Options: faiss, chromadb, pinecone
    CHROMADB_PERSIST_DIR = "./chromadb_data"
    
    # LLM configuration
    LLM_PROVIDER = "openai"  # Options: openai, huggingface, ollama
    DEFAULT_MODEL = "gpt-3.5-turbo"
    TEMPERATURE = 0.7
    MAX_TOKENS = 1000
    
    # API keys (set via environment variables)
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
    PINECONE_ENVIRONMENT = os.getenv("PINECONE_ENVIRONMENT")
    
    # Performance settings
    MAX_CONCURRENT_UPLOADS = 3
    CACHE_ENABLED = True
    BATCH_SIZE = 32
    
    # Search settings
    DEFAULT_MAX_RESULTS = 5
    DEFAULT_SIMILARITY_THRESHOLD = 0.7
    
    @classmethod
    def create_directories(cls):
        """Create necessary directories"""
        Path(cls.UPLOAD_DIR).mkdir(exist_ok=True)
        if cls.VECTOR_DB_TYPE == "chromadb":
            Path(cls.CHROMADB_PERSIST_DIR).mkdir(exist_ok=True)

# Chunking strategies
CHUNKING_STRATEGIES = {
    "fixed": {
        "name": "Fixed Size",
        "description": "Split text into fixed-size chunks with overlap"
    },
    "semantic": {
        "name": "Semantic",
        "description": "Split text based on semantic boundaries (sentences, paragraphs)"
    },
    "recursive": {
        "name": "Recursive",
        "description": "Recursively split text using multiple separators"
    }
}

# Embedding model options
EMBEDDING_MODELS = {
    "all-MiniLM-L6-v2": {
        "name": "MiniLM v2 (Fast)",
        "dimensions": 384,
        "description": "Fast and efficient, good for most use cases"
    },
    "all-mpnet-base-v2": {
        "name": "MPNet (Balanced)",
        "dimensions": 768,
        "description": "Balanced performance and quality"
    },
    "all-MiniLM-L12-v2": {
        "name": "MiniLM v12 (Quality)",
        "dimensions": 384,
        "description": "Higher quality embeddings, slower processing"
    }
}

# LLM provider configurations
LLM_CONFIGS = {
    "openai": {
        "models": ["gpt-3.5-turbo", "gpt-4", "gpt-4-turbo"],
        "api_key_required": True
    },
    "huggingface": {
        "models": ["microsoft/DialoGPT-medium", "google/flan-t5-large"],
        "api_key_required": False
    },
    "ollama": {
        "models": ["llama2", "mistral", "codellama"],
        "api_key_required": False
    }
}