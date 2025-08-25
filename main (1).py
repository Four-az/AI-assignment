from fastapi import FastAPI, HTTPException, File, UploadFile, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import os
import json
import uuid
from datetime import datetime
from typing import List, Dict, Optional
import asyncio
import logging
from pydantic import BaseModel
import numpy as np
import fitz  # PyMuPDF
from sentence_transformers import SentenceTransformer
import faiss
import pandas as pd
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="RAG Document Q&A System",
    description="AI-powered PDF document question answering using RAG",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configuration
class Config:
    UPLOAD_DIR = "uploads"
    CHUNK_SIZE = 500
    CHUNK_OVERLAP = 50
    EMBEDDING_MODEL = "all-MiniLM-L6-v2"
    MAX_FILE_SIZE = 100 * 1024 * 1024  # 100MB
    ALLOWED_EXTENSIONS = {".pdf"}
    
config = Config()

# Data models
class DocumentInfo(BaseModel):
    id: str
    name: str
    pages: int
    chunks: int
    processed: bool
    upload_time: str
    file_size: int

class QueryRequest(BaseModel):
    question: str
    max_results: int = 5
    similarity_threshold: float = 0.7

class QueryResponse(BaseModel):
    answer: str
    sources: List[Dict[str, any]]
    response_time: float

class RAGSystem:
    def __init__(self):
        self.embedding_model = SentenceTransformer(config.EMBEDDING_MODEL)
        self.documents: Dict[str, DocumentInfo] = {}
        self.chunks: List[Dict] = []
        self.embeddings = None
        self.vector_index = None
        self.setup_directories()
        
    def setup_directories(self):
        Path(config.UPLOAD_DIR).mkdir(exist_ok=True)
        
    def extract_text_from_pdf(self, file_path: str) -> List[Dict]:
        """Extract text from PDF using PyMuPDF"""
        chunks = []
        try:
            doc = fitz.open(file_path)
            
            for page_num in range(doc.page_count):
                page = doc.load_page(page_num)
                text = page.get_text()
                
                # Simple chunking by sentences/paragraphs
                paragraphs = text.split('\n\n')
                for para in paragraphs:
                    if len(para.strip()) > 50:  # Skip very short paragraphs
                        chunks.append({
                            'text': para.strip(),
                            'page': page_num + 1,
                            'document_id': None  # Will be set later
                        })
                        
            doc.close()
            return chunks
            
        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {str(e)}")
            return []
            
    def create_chunks(self, text_chunks: List[Dict], chunk_size: int = None) -> List[Dict]:
        """Create semantic chunks from extracted text"""
        chunk_size = chunk_size or config.CHUNK_SIZE
        processed_chunks = []
        
        for chunk in text_chunks:
            text = chunk['text']
            if len(text) <= chunk_size:
                processed_chunks.append(chunk)
            else:
                # Split large chunks while preserving sentences
                sentences = text.split('. ')
                current_chunk = ""
                
                for sentence in sentences:
                    if len(current_chunk + sentence) < chunk_size:
                        current_chunk += sentence + ". "
                    else:
                        if current_chunk:
                            processed_chunks.append({
                                **chunk,
                                'text': current_chunk.strip()
                            })
                        current_chunk = sentence + ". "
                
                if current_chunk:
                    processed_chunks.append({
                        **chunk,
                        'text': current_chunk.strip()
                    })
                    
        return processed_chunks
        
    def generate_embeddings(self, chunks: List[Dict]) -> np.ndarray:
        """Generate embeddings for text chunks"""
        texts = [chunk['text'] for chunk in chunks]
        embeddings = self.embedding_model.encode(texts, show_progress_bar=True)
        return embeddings
        
    def build_vector_index(self):
        """Build FAISS vector index"""
        if not self.chunks:
            return
            
        embeddings = self.generate_embeddings(self.chunks)
        dimension = embeddings.shape[1]
        
        # Use IndexFlatIP for cosine similarity
        self.vector_index = faiss.IndexFlatIP(dimension)
        # Normalize embeddings for cosine similarity
        faiss.normalize_L2(embeddings)
        self.vector_index.add(embeddings.astype('float32'))
        self.embeddings = embeddings
        
    async def process_document(self, file_path: str, document_id: str, filename: str) -> DocumentInfo:
        """Process uploaded document"""
        try:
            # Extract text chunks
            text_chunks = self.extract_text_from_pdf(file_path)
            if not text_chunks:
                raise Exception("No text could be extracted from the PDF")
                
            # Create semantic chunks
            processed_chunks = self.create_chunks(text_chunks)
            
            # Add document ID to chunks
            for chunk in processed_chunks:
                chunk['document_id'] = document_id
                chunk['id'] = str(uuid.uuid4())
                
            # Add to system
            self.chunks.extend(processed_chunks)
            
            # Get file info
            file_size = os.path.getsize(file_path)
            pages = len(set(chunk['page'] for chunk in processed_chunks))
            
            # Create document info
            doc_info = DocumentInfo(
                id=document_id,
                name=filename,
                pages=pages,
                chunks=len(processed_chunks),
                processed=True,
                upload_time=datetime.now().isoformat(),
                file_size=file_size
            )
            
            self.documents[document_id] = doc_info
            
            # Rebuild vector index
            self.build_vector_index()
            
            return doc_info
            
        except Exception as e:
            logger.error(f"Error processing document {filename}: {str(e)}")
            raise HTTPException(status_code=500, detail=f"Error processing document: {str(e)}")
            
    def search_similar_chunks(self, query: str, max_results: int = 5, threshold: float = 0.7) -> List[Dict]:
        """Search for similar chunks using vector similarity"""
        if not self.vector_index or not self.chunks:
            return []
            
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query])
        faiss.normalize_L2(query_embedding)
        
        # Search for similar chunks
        scores, indices = self.vector_index.search(query_embedding.astype('float32'), max_results * 2)
        
        # Filter by threshold and format results
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if score >= threshold and idx < len(self.chunks):
                chunk = self.chunks[idx].copy()
                chunk['similarity_score'] = float(score)
                results.append(chunk)
                
        return results[:max_results]
        
    def generate_answer(self, query: str, context_chunks: List[Dict]) -> str:
        """Generate answer using retrieved context (simulated LLM response)"""
        if not context_chunks:
            return "I couldn't find relevant information in the documents to answer your question."
            
        # Combine context
        context = "\n\n".join([chunk['text'] for chunk in context_chunks])
        
        # Simulate intelligent response generation
        # In a real implementation, this would call OpenAI/Hugging Face API
        response_templates = {
            "transformer": f"Based on the documents, the transformer architecture is a revolutionary neural network design. {context[:500]}...",
            "machine learning": f"Regarding machine learning, the documents explain: {context[:500]}...",
            "feature engineering": f"Feature engineering, as described in the documents: {context[:500]}...",
            "neural network": f"Neural networks, according to the source material: {context[:500]}...",
        }
        
        query_lower = query.lower()
        for key, template in response_templates.items():
            if key in query_lower:
                return template
                
        # Default response
        return f"Based on the retrieved context: {context[:800]}..."

# Initialize RAG system
rag_system = RAGSystem()

# API Endpoints
@app.get("/", response_class=HTMLResponse)
async def read_root():
    """Serve the main HTML page"""
    try:
        with open("index.html", "r") as f:
            content = f.read()
        return HTMLResponse(content=content)
    except FileNotFoundError:
        return HTMLResponse("<h1>RAG System API</h1><p>Frontend files not found. Please check the deployment.</p>")

@app.post("/upload", response_model=DocumentInfo)
async def upload_document(file: UploadFile = File(...)):
    """Upload and process a PDF document"""
    # Validate file
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
        
    if file.size > config.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File size exceeds maximum limit")
        
    # Generate unique document ID
    document_id = str(uuid.uuid4())
    file_path = os.path.join(config.UPLOAD_DIR, f"{document_id}_{file.filename}")
    
    # Save uploaded file
    try:
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
            
        # Process document
        doc_info = await rag_system.process_document(file_path, document_id, file.filename)
        return doc_info
        
    except Exception as e:
        # Clean up file if processing failed
        if os.path.exists(file_path):
            os.remove(file_path)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/documents", response_model=List[DocumentInfo])
async def get_documents():
    """Get list of all uploaded documents"""
    return list(rag_system.documents.values())

@app.delete("/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document and its chunks"""
    if document_id not in rag_system.documents:
        raise HTTPException(status_code=404, detail="Document not found")
        
    # Remove chunks
    rag_system.chunks = [chunk for chunk in rag_system.chunks if chunk['document_id'] != document_id]
    
    # Remove document info
    del rag_system.documents[document_id]
    
    # Rebuild index
    rag_system.build_vector_index()
    
    # Remove file
    doc_files = [f for f in os.listdir(config.UPLOAD_DIR) if f.startswith(document_id)]
    for file in doc_files:
        os.remove(os.path.join(config.UPLOAD_DIR, file))
        
    return {"message": "Document deleted successfully"}

@app.post("/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """Query documents and get AI-generated response"""
    start_time = datetime.now()
    
    try:
        # Search for similar chunks
        similar_chunks = rag_system.search_similar_chunks(
            request.question, 
            request.max_results, 
            request.similarity_threshold
        )
        
        # Generate answer
        answer = rag_system.generate_answer(request.question, similar_chunks)
        
        # Format sources
        sources = []
        for chunk in similar_chunks:
            doc_name = next((doc.name for doc in rag_system.documents.values() 
                           if doc.id == chunk['document_id']), "Unknown")
            sources.append({
                "document": doc_name,
                "page": chunk['page'],
                "text": chunk['text'][:200] + "..." if len(chunk['text']) > 200 else chunk['text'],
                "similarity_score": chunk['similarity_score']
            })
            
        response_time = (datetime.now() - start_time).total_seconds()
        
        return QueryResponse(
            answer=answer,
            sources=sources,
            response_time=response_time
        )
        
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/stats")
async def get_stats():
    """Get system statistics"""
    return {
        "total_documents": len(rag_system.documents),
        "total_chunks": len(rag_system.chunks),
        "total_queries": 0,  # Would be tracked in a real implementation
        "vector_index_size": rag_system.vector_index.ntotal if rag_system.vector_index else 0
    }

# Mount static files (CSS, JS)
if os.path.exists("static"):
    app.mount("/static", StaticFiles(directory="static"), name="static")

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)