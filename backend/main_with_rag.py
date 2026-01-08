"""
Enhanced FastAPI Backend with RAG System
Original: Investment Research Aggregator
New: Financial Document Q&A with RAG
"""

import json
import os
import logging
import shutil
from pathlib import Path
from datetime import datetime
from typing import List
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import pandas as pd
import requests

# RAG System imports
from rag_system import (
    DocumentProcessor,
    VectorStoreManager, 
    QAChain,
    QueryRequest,
    QueryResponse,
    DocumentUpload,
    SourceDocument
)

# =============================
# Logging Setup
# =============================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# =============================
# FastAPI App
# =============================
app = FastAPI(
    title="Smart Investment Research Aggregator + RAG Q&A",
    description="Investment research synthesis + Financial document Q&A system",
    version="2.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =============================
# Configuration
# =============================
UPLOAD_DIR = Path(__file__).parent / "uploads"
CHROMA_DIR = Path(__file__).parent / "chroma_db"
UPLOAD_DIR.mkdir(exist_ok=True)
CHROMA_DIR.mkdir(exist_ok=True)

# Gemini API Key (loaded from .env file)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

# =============================
# RAG System Initialization
# =============================
rag_initialized = False
document_processor = None
vector_store_manager = None
qa_chain = None

def initialize_rag_system():
    """Initialize RAG system components"""
    global rag_initialized, document_processor, vector_store_manager, qa_chain
    
    try:
        if not GEMINI_API_KEY:
            logger.warning("GEMINI_API_KEY not set. RAG system will not be available.")
            return
        
        logger.info("Initializing RAG system...")
        logger.info(f"API Key loaded: {GEMINI_API_KEY[:20]}...")  # Show first 20 chars for verification
        
        # Initialize components
        document_processor = DocumentProcessor(chunk_size=1000, chunk_overlap=200)
        vector_store_manager = VectorStoreManager(persist_directory=str(CHROMA_DIR))
        qa_chain = QAChain(vector_store_manager, GEMINI_API_KEY)
        
        rag_initialized = True
        logger.info("✅ RAG system initialized successfully!")
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize RAG system: {e}")
        rag_initialized = False

# Initialize on startup
@app.on_event("startup")
async def startup_event():
    """Initialize RAG system on startup"""
    initialize_rag_system()

# =============================
# Serve React Build (Original)
# =============================
react_build_path = os.path.join(os.path.dirname(__file__), "..", "React", "my-app", "build")
if os.path.exists(react_build_path):
    app.mount("/static", StaticFiles(directory=os.path.join(react_build_path, "static")), name="static")

    @app.get("/{full_path:path}")
    async def serve_react_app(full_path: str):
        index_file = os.path.join(react_build_path, "index.html")
        return FileResponse(index_file)

# =============================
# Original Research Endpoints
# =============================

# OpenRouter Setup (Original)
OPENROUTER_API_KEY = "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"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL_NAME = "deepseek/deepseek-r1"

class ResearchRequest(BaseModel):
    company: str
    ticker: str

@app.post("/api/research", response_model=dict)
async def generate_research(request: ResearchRequest):
    """Original research synthesis endpoint"""
    try:
        csv_path = os.path.join(os.path.dirname(__file__), "data.csv")
        df = pd.read_csv(csv_path)
        
        company_data = df[
            (df["company"].str.lower() == request.company.lower()) |
            (df["ticker"].str.upper() == request.ticker.upper())
        ]
        
        if company_data.empty:
            raise HTTPException(status_code=404, detail="Company not found in dataset")
        
        research_texts = company_data["research_text"].tolist()
        combined_text = "\n\n".join(research_texts)
        
        prompt = f"""You are an expert financial analyst. Analyze the following research for {request.company} ({request.ticker}) and return a JSON response with this exact structure:

{{
  "consensus_view": "string describing the overall consensus",
  "conflicting_opinions": ["list", "of", "conflicting", "viewpoints"],
  "confidence_score": 0.85,
  "key_risks": ["list", "of", "key", "risks"]
}}

Research data:
{combined_text[:3000]}

Return only valid JSON, no additional text."""

        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:3000",
            "X-Title": "V Smart Investment Research"
        }
        
        payload = {
            "model": MODEL_NAME,
            "messages": [
                {"role": "system", "content": "You are a financial analyst. Always respond with valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            "temperature": 0.3,
            "max_tokens": 1000,
            "top_p": 1.0
        }
        
        response = requests.post(OPENROUTER_URL, json=payload, headers=headers, timeout=30)
        
        if response.status_code != 200:
            logger.error(f"OpenRouter API error: {response.status_code}")
            raise HTTPException(status_code=response.status_code, detail="OpenRouter API error")
        
        result = response.json()
        model_output = result["choices"][0]["message"]["content"].strip()
        
        start_idx = model_output.find('{')
        end_idx = model_output.rfind('}') + 1
        json_str = model_output[start_idx:end_idx]
        brief_json = json.loads(json_str)
        
        return {"company": request.company, "ticker": request.ticker, "brief": brief_json}
        
    except Exception as e:
        logger.error(f"Error in research endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# =============================
# NEW RAG Q&A ENDPOINTS
# =============================

@app.get("/api/rag/health")
async def rag_health_check():
    """Check RAG system health"""
    if not rag_initialized:
        return {
            "status": "error",
            "message": "RAG system not initialized. Please set GEMINI_API_KEY environment variable."
        }
    
    try:
        stats = vector_store_manager.get_collection_stats()
        return {
            "status": "healthy",
            "rag_system": "initialized",
            "vector_store": "operational",
            "documents_count": stats.get("total_documents", 0),
            "gemini_model": "gemini-1.5-flash"
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

@app.post("/api/rag/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a PDF document and add to vector store
    """
    if not rag_initialized:
        raise HTTPException(
            status_code=503, 
            detail="RAG system not initialized. Set GEMINI_API_KEY."
        )
    
    # Validate file type
    if not file.filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")
    
    try:
        # Save uploaded file
        file_path = UPLOAD_DIR / file.filename
        
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        logger.info(f"Saved file: {file.filename}")
        
        # Process PDF and add to vector store
        chunks = document_processor.process_pdf(str(file_path))
        doc_ids = vector_store_manager.add_documents(chunks)
        
        logger.info(f"Added {len(doc_ids)} chunks to vector store")
        
        return {
            "filename": file.filename,
            "status": "success",
            "chunks_added": len(doc_ids),
            "file_size": file_path.stat().st_size,
            "upload_time": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Error uploading document: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.post("/api/rag/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """
    Query the RAG system with a question
    """
    if not rag_initialized:
        raise HTTPException(
            status_code=503,
            detail="RAG system not initialized. Set GEMINI_API_KEY."
        )
    
    try:
        logger.info(f"Processing query: {request.query}")
        
        # Get answer from QA chain
        result = qa_chain.answer_question(
            query=request.query,
            max_results=request.max_results
        )
        
        # Format response
        response = QueryResponse(
            query=request.query,
            answer=result["answer"],
            sources=[
                SourceDocument(**source) for source in result["sources"]
            ],
            confidence_score=result["confidence_score"]
        )
        
        return response
        
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")

@app.get("/api/rag/documents")
async def list_documents():
    """
    List all uploaded documents
    """
    try:
        files = list(UPLOAD_DIR.glob("*.pdf"))
        
        documents = [
            {
                "filename": f.name,
                "file_size": f.stat().st_size,
                "upload_time": datetime.fromtimestamp(f.stat().st_mtime).isoformat()
            }
            for f in files
        ]
        
        return {
            "documents": documents,
            "total_count": len(documents)
        }
        
    except Exception as e:
        logger.error(f"Error listing documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/rag/documents/{filename}")
async def delete_document(filename: str):
    """
    Delete an uploaded document
    """
    try:
        file_path = UPLOAD_DIR / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="Document not found")
        
        file_path.unlink()
        logger.info(f"Deleted document: {filename}")
        
        return {
            "status": "success",
            "message": f"Document {filename} deleted successfully"
        }
        
    except Exception as e:
        logger.error(f"Error deleting document: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/rag/reset")
async def reset_vector_store():
    """
    Reset the entire vector store (delete all embeddings)
    """
    if not rag_initialized:
        raise HTTPException(status_code=503, detail="RAG system not initialized")
    
    try:
        vector_store_manager.delete_collection()
        logger.info("Vector store reset successfully")
        
        # Reinitialize
        initialize_rag_system()
        
        return {
            "status": "success",
            "message": "Vector store reset successfully"
        }
        
    except Exception as e:
        logger.error(f"Error resetting vector store: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# =============================
# Health Check
# =============================
@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "message": "API is running",
        "features": {
            "research_aggregator": "enabled",
            "rag_qa_system": "enabled" if rag_initialized else "disabled"
        }
    }

# =============================
# Run with: uvicorn main_with_rag:app --reload
# =============================
