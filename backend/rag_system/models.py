"""
Pydantic models for RAG API requests and responses
"""

from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class DocumentUpload(BaseModel):
    """Model for document upload metadata"""
    filename: str
    file_size: int
    upload_time: datetime = Field(default_factory=datetime.now)
    document_id: str


class QueryRequest(BaseModel):
    """Model for query request"""
    query: str = Field(..., min_length=3, max_length=1000)
    max_results: int = Field(default=3, ge=1, le=10)
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "What was the revenue growth in Q3 2024?",
                "max_results": 3
            }
        }


class SourceDocument(BaseModel):
    """Model for source document citation"""
    filename: str
    page_number: Optional[int] = None
    content: str
    score: float


class QueryResponse(BaseModel):
    """Model for query response with citations"""
    query: str
    answer: str
    sources: List[SourceDocument]
    confidence_score: float
    timestamp: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "What was the revenue growth?",
                "answer": "The revenue grew by 15% year-over-year in Q3 2024.",
                "sources": [
                    {
                        "filename": "Q3_earnings_report.pdf",
                        "page_number": 5,
                        "content": "Revenue increased 15% YoY...",
                        "relevance_score": 0.92
                    }
                ],
                "confidence_score": 0.89,
                "timestamp": "2024-01-15T10:30:00"
            }
        }


class DocumentListResponse(BaseModel):
    """Model for listing uploaded documents"""
    documents: List[DocumentUpload]
    total_count: int


class HealthCheck(BaseModel):
    """Model for health check response"""
    status: str
    rag_system: str
    vector_store: str
    documents_count: int
