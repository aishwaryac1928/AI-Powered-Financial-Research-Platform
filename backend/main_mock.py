"""
Mock FastAPI Backend - No External APIs Required
For quick testing without OpenRouter/Gemini API keys
"""

import os
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# =============================
# FastAPI App
# =============================
app = FastAPI(
    title="Smart Investment Research Aggregator (Mock)",
    description="Investment research synthesis - Mock version for testing",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =============================
# Request / Response Models
# =============================
class ResearchRequest(BaseModel):
    company: str
    ticker: str

# =============================
# Mock Research Endpoint
# =============================
@app.post("/api/research", response_model=dict)
async def generate_research(request: ResearchRequest):
    """
    Mock research synthesis endpoint - returns realistic data without external APIs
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
        
        # Generate mock analysis based on data
        brief = generate_mock_brief(request.company, request.ticker, research_texts)
        
        return {
            "company": request.company,
            "ticker": request.ticker,
            "brief": brief
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def generate_mock_brief(company: str, ticker: str, research_texts: list) -> dict:
    """
    Generate a mock research brief based on the CSV data
    """
    # Analyze the research texts for common themes
    combined_text = " ".join(research_texts).lower()
    
    # Simple keyword-based analysis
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
    
    # Generate consensus view
    if is_positive and has_innovation:
        consensus = f"{company} ({ticker}) shows strong fundamentals with significant innovation potential. Market sentiment is generally positive with analysts highlighting growth opportunities in key segments."
    elif is_positive:
        consensus = f"{company} ({ticker}) demonstrates solid performance with steady growth. The company maintains a strong competitive position in its market."
    elif is_negative:
        consensus = f"{company} ({ticker}) faces challenges in the current market environment. Analysts are cautiously monitoring key metrics and market conditions."
    else:
        consensus = f"{company} ({ticker}) presents a mixed outlook with both opportunities and risks. Analysts suggest careful evaluation of recent developments."
    
    # Generate conflicting opinions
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
    
    # Add more conflicting opinions
    if has_competition:
        conflicting.append("Perspectives differ on competitive positioning and market share trends")
    if has_innovation:
        conflicting.append("Analysts divided on the commercial viability of new product initiatives")
    
    # Generate confidence score
    confidence = 0.75 if len(research_texts) >= 3 else 0.65
    if is_positive and not is_negative:
        confidence += 0.1
    
    # Generate key risks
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
        "conflicting_opinions": conflicting[:3],  # Limit to 3
        "confidence_score": round(confidence, 2),
        "key_risks": key_risks[:4]  # Limit to 4
    }

# =============================
# Health Check
# =============================
@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "message": "Mock API is running",
        "mode": "mock"
    }

@app.get("/")
async def root():
    return {
        "message": "Smart Investment Research Aggregator - Mock API",
        "docs": "/docs"
    }

# =============================
# Run with: uvicorn main_mock:app --reload --port 8000
# =============================
