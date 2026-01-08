"""
Enhanced FastAPI Backend - Fully Powered by Gemini AI
Features:
1. AI-powered research synthesis using Gemini
2. RAG Q&A system for PDF documents
3. Single API key (Gemini) for everything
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

from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import pandas as pd
import google.generativeai as genai

# RAG System imports
from rag_system import (
    DocumentProcessor,
    VectorStoreManager, 
    QAChain,
    QueryRequest,
    QueryResponse,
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
    title="Smart Investment Research Aggregator - Full Gemini AI",
    description="AI-powered investment research + RAG Q&A - All powered by Gemini",
    version="3.0.0"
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
# Gemini Configuration
# =============================
gemini_model = None

def initialize_gemini():
    """Initialize Gemini for research synthesis"""
    global gemini_model
    
    try:
        if not GEMINI_API_KEY:
            logger.warning("GEMINI_API_KEY not set. AI features will not be available.")
            return False
        
        logger.info("Initializing Gemini AI...")
        genai.configure(api_key=GEMINI_API_KEY)
        gemini_model = genai.GenerativeModel('models/gemini-2.5-flash')
        logger.info("✅ Gemini AI initialized successfully!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize Gemini: {e}")
        return False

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
            return False
        
        logger.info("Initializing RAG system...")
        
        # Initialize components
        document_processor = DocumentProcessor(chunk_size=1000, chunk_overlap=200)
        vector_store_manager = VectorStoreManager(persist_directory=str(CHROMA_DIR))
        qa_chain = QAChain(vector_store_manager, GEMINI_API_KEY)
        
        rag_initialized = True
        logger.info("✅ RAG system initialized successfully!")
        return True
        
    except Exception as e:
        logger.error(f"❌ Failed to initialize RAG system: {e}")
        rag_initialized = False
        return False

# Initialize on startup
@app.on_event("startup")
async def startup_event():
    """Initialize systems on startup"""
    gemini_ready = initialize_gemini()
    rag_ready = initialize_rag_system()
    
    if gemini_ready and rag_ready:
        logger.info("🚀 All systems initialized - Full AI features available!")
    elif gemini_ready:
        logger.info("⚠️ Gemini ready but RAG system failed")
    else:
        logger.warning("⚠️ Running in limited mode - set GEMINI_API_KEY for AI features")

# =============================
# Request / Response Models
# =============================
class ResearchRequest(BaseModel):
    company: str
    ticker: str

# =============================
# AI-Powered Research Endpoint
# =============================
@app.post("/api/research", response_model=dict)
async def generate_research(request: ResearchRequest):
    """
    AI-powered research synthesis using Gemini
    """
    try:
        # Load data from CSV
        csv_path = os.path.join(os.path.dirname(__file__), "data.csv")
        df = pd.read_csv(csv_path)
        
        # Find company data
        company_data = df[
            (df["company"].str.lower() == request.company.lower()) |
            (df["ticker"].str.upper() == request.ticker.upper())
        ]
        
        if company_data.empty:
            raise HTTPException(status_code=404, detail="Company not found in dataset")
        
        # Get research texts
        research_texts = company_data["research_text"].tolist()
        combined_text = "\n\n".join(research_texts)
        
        # If Gemini is available, use AI synthesis
        if gemini_model:
            logger.info(f"Using Gemini AI for {request.company} analysis")
            brief = await generate_ai_brief(request.company, request.ticker, combined_text)
        else:
            # Fallback to mock version
            logger.warning("Gemini not available, using mock analysis")
            brief = generate_mock_brief(request.company, request.ticker, research_texts)
        
        return {
            "company": request.company,
            "ticker": request.ticker,
            "brief": brief,
            "ai_powered": gemini_model is not None
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in research endpoint: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def generate_ai_brief(company: str, ticker: str, combined_text: str) -> dict:
    """
    Generate research brief using Gemini AI
    """
    try:
        prompt = f"""You are an expert financial analyst. Analyze the following investment research data for {company} ({ticker}).

Research Data:
{combined_text[:4000]}

Please provide a comprehensive analysis in JSON format with the following structure:
{{
  "consensus_view": "A clear summary of the overall market consensus on this company (2-3 sentences)",
  "conflicting_opinions": ["list of 3-4 specific conflicting viewpoints from different analysts"],
  "confidence_score": 0.85,
  "key_risks": ["list of 4-5 specific key risks or concerns mentioned"]
}}

Important:
- Be specific and professional
- Base your analysis strictly on the provided data
- The confidence_score should be between 0 and 1
- Return ONLY valid JSON, no markdown formatting or additional text
"""

        # Generate response
        response = gemini_model.generate_content(prompt)
        response_text = response.text.strip()
        
        # Clean up response (remove markdown if present)
        if "```json" in response_text:
            response_text = response_text.split("```json")[1].split("```")[0].strip()
        elif "```" in response_text:
            response_text = response_text.split("```")[1].split("```")[0].strip()
        
        # Parse JSON
        brief = json.loads(response_text)
        
        # Validate structure
        required_keys = ["consensus_view", "conflicting_opinions", "confidence_score", "key_risks"]
        if not all(key in brief for key in required_keys):
            raise ValueError("Invalid response structure from AI")
        
        logger.info(f"✅ AI analysis generated for {company}")
        return brief
        
    except json.JSONDecodeError as e:
        logger.error(f"JSON parsing error: {e}")
        logger.error(f"Response text: {response_text}")
        # Fallback to mock
        return generate_mock_brief(company, ticker, [combined_text])
    except Exception as e:
        logger.error(f"AI generation error: {e}")
        # Fallback to mock
        return generate_mock_brief(company, ticker, [combined_text])

def generate_mock_brief(company: str, ticker: str, research_texts: list) -> dict:
    """
    Fallback mock analysis (same as before)
    """
    combined_text = " ".join(research_texts).lower()
    
    is_positive = any(word in combined_text for word in [
        "strong", "growth", "positive", "increase", "bullish", "opportunity"
    ])
    
    is_negative = any(word in combined_text for word in [
        "risk", "concern", "decline", "bearish", "weakness", "pressure"
    ])
    
    has_innovation = any(word in combined_text for word in [
        "innovation", "ai", "technology", "platform", "digital"
    ])
    
    has_competition = any(word in combined_text for word in [
        "competition", "competitive", "market share", "rival"
    ])
    
    if is_positive and has_innovation:
        consensus = f"{company} ({ticker}) shows strong fundamentals with significant innovation potential. Market sentiment is generally positive with analysts highlighting growth opportunities in key segments."
    elif is_positive:
        consensus = f"{company} ({ticker}) demonstrates solid performance with steady growth. The company maintains a strong competitive position in its market."
    elif is_negative:
        consensus = f"{company} ({ticker}) faces challenges in the current market environment. Analysts are cautiously monitoring key metrics and market conditions."
    else:
        consensus = f"{company} ({ticker}) presents a mixed outlook with both opportunities and risks. Analysts suggest careful evaluation of recent developments."
    
    conflicting = []
    if is_positive and is_negative:
        conflicting.append("Bulls argue strong innovation will drive future growth, while bears point to near-term margin pressures")
        conflicting.append("Some analysts see market expansion opportunities, others warn about intensifying competition")
    elif is_positive:
        conflicting.append("Growth optimists vs. valuation concerns among conservative analysts")
        conflicting.append("Debate over sustainability of current momentum")
    else:
        conflicting.append("Disagreement on timing of potential recovery")
        conflicting.append("Mixed views on management's strategic initiatives")
    
    if has_competition:
        conflicting.append("Perspectives differ on competitive positioning and market share trends")
    if has_innovation:
        conflicting.append("Analysts divided on the commercial viability of new product initiatives")
    
    confidence = 0.75 if len(research_texts) >= 3 else 0.65
    if is_positive and not is_negative:
        confidence += 0.1
    
    key_risks = [
        "Market volatility and macroeconomic uncertainties",
        "Regulatory changes affecting the industry",
    ]
    
    if has_competition:
        key_risks.append("Intensifying competitive pressures and market share risks")
    if has_innovation:
        key_risks.append("Technology adoption challenges and execution risks")
    if is_negative:
        key_risks.append("Operational challenges and margin compression")
    
    key_risks.append("Supply chain disruptions and cost inflation")
    
    return {
        "consensus_view": consensus,
        "conflicting_opinions": conflicting[:3],
        "confidence_score": round(confidence, 2),
        "key_risks": key_risks[:4]
    }

# =============================
# RAG Q&A ENDPOINTS
# =============================

@app.get("/api/rag/health")
async def rag_health_check():
    """Check RAG system health"""
    if not rag_initialized:
        return {
            "status": "unavailable",
            "message": "RAG system not initialized. Please set GEMINI_API_KEY environment variable."
        }
    
    try:
        stats = vector_store_manager.get_collection_stats()
        return {
            "status": "healthy",
            "rag_system": "initialized",
            "vector_store": "operational",
            "documents_count": stats.get("total_documents", 0),
            "gemini_model": "gemini-2.5-flash",
            "ai_research": "enabled" if gemini_model else "disabled"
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
            "upload_time": datetime.now().isoformat(),
            "message": f"Successfully processed and indexed {file.filename}"
        }
        
    except Exception as e:
        logger.error(f"Error uploading document: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")

@app.post("/api/rag/query", response_model=QueryResponse)
async def query_documents(request: QueryRequest):
    """
    Query the RAG system with a question about uploaded documents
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
        
        logger.info(f"✅ Query answered with {len(response.sources)} sources")
        return response
        
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=f"Query failed: {str(e)}")

@app.get("/api/rag/documents")
async def list_documents():
    """List all uploaded PDF documents"""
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
    """Delete an uploaded document"""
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

# =============================
# System Health & Info
# =============================
@app.get("/api/health")
async def health_check():
    """Overall system health check"""
    return {
        "status": "healthy",
        "message": "All systems operational",
        "features": {
            "ai_research_synthesis": "enabled" if gemini_model else "disabled",
            "rag_qa_system": "enabled" if rag_initialized else "disabled",
            "pdf_document_processing": "enabled" if rag_initialized else "disabled"
        },
        "ai_provider": "Google Gemini",
        "version": "3.0.0"
    }

@app.get("/")
async def root():
    """API root with feature overview"""
    return {
        "message": "Smart Investment Research Aggregator - Full AI Edition",
        "powered_by": "Google Gemini AI",
        "features": [
            "AI-powered investment research synthesis",
            "RAG-based document Q&A",
            "PDF upload and processing",
            "Vector search with ChromaDB",
            "Intelligent citations"
        ],
        "endpoints": {
            "docs": "/docs",
            "health": "/api/health",
            "rag_health": "/api/rag/health",
            "research": "/api/research",
            "upload_pdf": "/api/rag/upload",
            "query_pdf": "/api/rag/query"
        }
    }

# =============================
# Run with: uvicorn main_gemini_full:app --reload --port 8000
# =============================
