# 📊 Smart Investment Research Aggregator + RAG Q&A System

A comprehensive full-stack financial analysis platform that combines **investment research synthesis** with **AI-powered document Q&A** capabilities. Built with React, FastAPI, Google Gemini, and RAG (Retrieval-Augmented Generation) technology.

[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-61DAFB?style=flat&logo=react&logoColor=black)](https://reactjs.org/)
[![Google Gemini](https://img.shields.io/badge/Google_Gemini-4285F4?style=flat&logo=google&logoColor=white)](https://ai.google.dev/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-FF6F00?style=flat)](https://www.trychroma.com/)
[![LangChain](https://img.shields.io/badge/LangChain-121212?style=flat)](https://www.langchain.com/)

---

## 🎯 Overview

This project provides two powerful capabilities for financial analysts and investors:

### 1️⃣ **Investment Research Aggregator**
- Synthesizes research data from multiple sources
- Identifies consensus views and conflicting opinions
- Calculates confidence scores
- Highlights key investment risks
- Exports professional research briefs

### 2️⃣ **RAG-Based Document Q&A** (NEW! 🚀)
- Upload financial PDFs (earnings reports, 10-Ks, research papers)
- Ask natural language questions
- Get AI-powered answers with source citations
- Semantic search using ChromaDB vector database
- 100% FREE using Google Gemini API

---

## ✨ Key Features

### Investment Research Synthesis
- 📊 **Multi-Source Aggregation** - Combines insights from multiple research sources
- 🤖 **AI-Powered Synthesis** - Identifies consensus and conflicting viewpoints
- 📈 **Confidence Scoring** - AI-estimated reliability metrics
- ⚠️ **Risk Analysis** - Automatic identification of key investment risks
- 💾 **Export to DOCX** - Professional research brief generation
- 🎨 **Interactive UI** - Clean, intuitive React interface

### RAG Document Q&A System
- 📄 **PDF Processing** - Upload and process financial documents
- 🔍 **Semantic Search** - ChromaDB-powered vector similarity search
- 🤖 **Google Gemini Integration** - Fast, accurate AI responses
- 📝 **Source Citations** - Every answer includes document references
- 🎯 **Confidence Scores** - Reliability metrics for each response
- 🆓 **100% FREE** - No API costs, powered by free Gemini tier
- 📚 **Multi-Document Support** - Query across multiple documents
- 🗂️ **Document Management** - Upload, list, and delete documents via API

---

## 🏗️ Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                         Frontend (React)                     │
│  - Investment Research Form    - Document Upload Interface   │
│  - Research Brief Display      - Q&A Chat Interface         │
└────────────────┬────────────────────────────┬───────────────┘
                 │                            │
                 ▼                            ▼
┌────────────────────────────┐  ┌──────────────────────────────┐
│  Research Aggregator API   │  │    RAG Q&A System API        │
│  - Data synthesis          │  │  - Document processing       │
│  - Conflict detection      │  │  - Semantic search           │
│  - Confidence scoring      │  │  - Answer generation         │
└────────────┬───────────────┘  └──────────┬───────────────────┘
             │                              │
             ▼                              ▼
    ┌────────────────┐           ┌──────────────────────┐
    │   CSV Data     │           │  ChromaDB Vector DB  │
    │  (Mock Data)   │           │  - PDF embeddings    │
    └────────────────┘           │  - Semantic search   │
                                 └──────────┬───────────┘
                                            │
                                            ▼
                                 ┌──────────────────────┐
                                 │   Google Gemini AI   │
                                 │  - Answer generation │
                                 │  - Context synthesis │
                                 └──────────────────────┘
```

### Data Flow

**Research Aggregator Flow:**
```
User Input (Company/Ticker) → FastAPI Backend → CSV Data Fetch 
→ AI Synthesis → Consensus/Conflicts/Risks → Research Brief → User
```

**RAG Q&A Flow:**
```
PDF Upload → Text Extraction → Chunking → Embeddings → ChromaDB Storage
User Query → Semantic Search → Relevant Chunks → Gemini AI → Cited Answer
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.8+**
- **Node.js 14+** and npm
- **Google Gemini API Key** (FREE) - Get it at [https://aistudio.google.com/app/apikey](https://aistudio.google.com/app/apikey)

### Installation

#### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/Smart-Investment-Research-Aggregator.git
cd Smart-Investment-Research-Aggregator-main
```

#### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

#### 3. Configure Environment Variables

Create a `.env` file in the `backend` directory:

```bash
# backend/.env
GEMINI_API_KEY=your_actual_api_key_here
```

Or set environment variable directly:

```bash
# Windows PowerShell
$env:GEMINI_API_KEY="your_api_key_here"

# Linux/Mac
export GEMINI_API_KEY="your_api_key_here"
```

#### 4. Start Backend Server

```bash
# For RAG-enabled version (recommended)
python -m uvicorn main_with_rag:app --reload --port 8000

# For original version only
python -m uvicorn main:app --reload --port 8000
```

Backend will be available at: **http://127.0.0.1:8000**

#### 5. Frontend Setup

```bash
# Open new terminal
cd React/my-app

# Install dependencies
npm install

# Start development server
npm start
```

Frontend will run at: **http://localhost:3000**

---

## 📡 API Documentation

### Research Aggregator Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/research` | Get investment research synthesis |
| `GET` | `/api/health` | Health check |

**Example Request:**
```json
POST /api/research
{
  "company": "Tesla",
  "ticker": "TSLA"
}
```

**Example Response:**
```json
{
  "consensus_view": "Strong growth potential with increasing market share...",
  "conflicting_opinions": [
    "Valuation concerns vs. innovation premium",
    "Margin pressures vs. scale economies"
  ],
  "confidence_score": 0.75,
  "key_risks": [
    "Competition intensity",
    "Regulatory changes",
    "Supply chain disruptions"
  ]
}
```

### RAG Q&A Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/rag/health` | Check RAG system status |
| `POST` | `/api/rag/upload` | Upload PDF document |
| `POST` | `/api/rag/query` | Ask a question |
| `GET` | `/api/rag/documents` | List uploaded documents |
| `DELETE` | `/api/rag/documents/{filename}` | Delete document |
| `POST` | `/api/rag/reset` | Reset vector database |

**Example: Upload Document**
```python
import requests

with open("tesla_earnings_q3.pdf", 'rb') as f:
    files = {'file': f}
    response = requests.post(
        "http://localhost:8000/api/rag/upload",
        files=files
    )
    print(response.json())
```

**Example: Query Document**
```python
import requests

response = requests.post(
    "http://localhost:8000/api/rag/query",
    json={
        "query": "What was the total revenue in Q3?",
        "max_results": 3
    }
)

result = response.json()
print(f"Answer: {result['answer']}")
print(f"Confidence: {result['confidence_score']}")

for source in result['sources']:
    print(f"Source: {source['filename']} (Page {source['page_number']})")
```

**Interactive API Docs:** Visit http://localhost:8000/docs for Swagger UI

---

## 📦 Tech Stack

### Frontend
- **React** - Component-based UI framework
- **CSS3** - Modern styling
- **Axios** - HTTP client for API calls

### Backend
- **FastAPI** - High-performance Python web framework
- **Uvicorn** - ASGI server
- **Pandas** - Data manipulation
- **ReportLab** - PDF/DOCX generation

### AI & RAG System
- **Google Gemini 1.5 Flash** - Fast, accurate LLM (FREE tier)
- **LangChain** - RAG orchestration framework
- **ChromaDB** - Vector database for semantic search
- **sentence-transformers** - Text embeddings (all-MiniLM-L6-v2)
- **PyPDF2** - PDF text extraction

### Why These Technologies?

| Technology | Reason |
|------------|--------|
| **Gemini** | FREE (15 req/min, 1,500/day), fast responses (2-3s) |
| **ChromaDB** | FREE, local vector DB, no external dependencies |
| **LangChain** | Industry-standard RAG framework |
| **FastAPI** | Modern, fast, excellent documentation |
| **React** | Component reusability, large ecosystem |

---

## 💰 Cost Analysis

### RAG System Costs

| Component | Free Tier | Monthly Cost |
|-----------|-----------|--------------|
| Google Gemini API | 15 req/min, 1,500/day | **$0.00** |
| sentence-transformers | Unlimited (local) | **$0.00** |
| ChromaDB | Unlimited (local) | **$0.00** |
| LangChain | Open source | **$0.00** |
| **Total** | | **$0.00/month** |

**Comparison:**
- OpenAI GPT-3.5: ~$0.002/query = ~$30/month for typical usage
- Pinecone Vector DB: $70/month for hosted solution
- **This System: FREE forever!** ✨

---

## 🖼️ Web Interface Screenshots

### 1. Landing Page - Investment Research Input

The main interface where users can search for company research by name and ticker symbol.

![alt text](<Screenshot (723).png>)

**Features:**
- Clean, intuitive design
- Company name and ticker input fields
- Single-button research aggregation
- Minimal, professional UI

---

### 2. Research Brief - Consensus & Conflicts

After submitting a query, the system displays a comprehensive research analysis.

![alt text](<Screenshot (724).png>)

**Features:**
- **Consensus View**: Synthesized market opinion
- **Conflicting Opinions**: Contradictory analyst perspectives
- Clear separation of agreement vs. debate points
- Structured, easy-to-read format

---

### 3. Risk Analysis & Export

Complete research brief with confidence scoring and export capabilities.

![alt text](<Screenshot (725).png>)

![alt text](<Screenshot (726).png>)

**Features:**
- **Confidence Score**: AI-estimated reliability (0-1 scale)
- **Key Risks**: Highlighted downside factors
- **Export to DOCX**: Professional document generation
- One-click download functionality

---

## 📂 Project Structure

```
Smart-Investment-Research-Aggregator-main/
│
├── backend/                          # FastAPI Backend
│   ├── rag_system/                  # RAG System Module (NEW!)
│   │   ├── __init__.py              # Package initialization
│   │   ├── models.py                # Pydantic schemas
│   │   ├── document_processor.py   # PDF processing & chunking
│   │   ├── vector_store.py         # ChromaDB operations
│   │   └── qa_chain.py             # Gemini Q&A logic
│   │
│   ├── uploads/                     # PDF storage (NEW!)
│   ├── chroma_db/                   # Vector database (NEW!)
│   │
│   ├── main.py                      # Original research API
│   ├── main_with_rag.py            # Enhanced API with RAG (NEW!)
│   ├── main_gemini_full.py         # Full Gemini integration (NEW!)
│   ├── data.csv                     # Mock research data
│   ├── requirements.txt             # Python dependencies
│   ├── .env                         # Environment variables (create this)
│   │
│   └── 📚 Documentation (NEW!)
│       ├── QUICKSTART.md            # 5-minute setup guide
│       ├── RAG_README.md            # RAG system overview
│       ├── RAG_SETUP_GUIDE.md       # Detailed setup instructions
│       ├── RAG_USAGE_EXAMPLES.md    # Code examples
│       ├── RAG_ARCHITECTURE.md      # Technical architecture
│       └── PROJECT_SUMMARY.md       # Complete project summary
│
├── React/                           # React Frontend
│   └── my-app/
│       ├── src/
│       │   ├── components/         # React components
│       │   ├── App.js             # Main application
│       │   └── App.css            # Styling
│       ├── public/                # Static assets
│       ├── package.json           # npm dependencies
│       └── README.md              # Frontend docs
│
├── Screenshot (30).png             # UI Screenshots
├── Screenshot (31).png
├── Screenshot (32).png
│
├── README.md                       # This file
├── ARCHITECTURE.md                 # System architecture
├── TEST_PLAN.md                    # Testing documentation
└── AI_USAGE.md                     # AI assistance documentation
```

---

## 📚 Documentation

### Quick Links

| Document | Description |
|----------|-------------|
| **[QUICKSTART.md](backend/QUICKSTART.md)** | Get started in 5 minutes |
| **[RAG_README.md](backend/RAG_README.md)** | Complete RAG system overview |
| **[RAG_SETUP_GUIDE.md](backend/RAG_SETUP_GUIDE.md)** | Detailed setup & troubleshooting |
| **[RAG_USAGE_EXAMPLES.md](backend/RAG_USAGE_EXAMPLES.md)** | 10+ working code examples |
| **[RAG_ARCHITECTURE.md](backend/RAG_ARCHITECTURE.md)** | Technical architecture details |
| **[ARCHITECTURE.md](ARCHITECTURE.md)** | Overall system architecture |

### RAG System Documentation Highlights

- 🚀 **5-Minute Setup** - Get running quickly with QUICKSTART.md
- 💻 **Code Examples** - 10+ complete usage examples
- 🏗️ **Architecture** - Understand the system design
- 🐛 **Troubleshooting** - Common issues and solutions
- 📊 **Performance Metrics** - Response times and quality metrics

---

## 🎓 Use Cases

### Investment Research Aggregator
✅ Synthesize multiple analyst reports  
✅ Identify market consensus quickly  
✅ Spot conflicting opinions and debates  
✅ Assess investment confidence levels  
✅ Generate professional research briefs  

### RAG Document Q&A
✅ **Earnings Analysis** - Query quarterly/annual reports  
✅ **Due Diligence** - Quick information retrieval from 10-Ks  
✅ **Research Synthesis** - Extract insights from analyst reports  
✅ **Competitive Analysis** - Compare multiple company filings  
✅ **Risk Assessment** - Identify risk factors from disclosures  

### Example Queries for RAG System
- "What was the revenue growth rate in Q3?"
- "Summarize the key risk factors mentioned"
- "What guidance did management provide for next quarter?"
- "Compare gross margins between Q2 and Q3"
- "What are the main growth drivers mentioned?"

---

## 🚀 Performance Metrics

### Research Aggregator
- **Response Time**: 1-2 seconds for synthesis
- **Data Sources**: Configurable (currently mock CSV)
- **Export Speed**: <1 second for DOCX generation

### RAG Q&A System
- **First Query**: 5-8 seconds (downloads embedding model once, ~120MB)
- **Subsequent Queries**: 2-3 seconds
- **PDF Upload**: ~1-2 seconds per page
- **Search Latency**: <1 second
- **Answer Quality**: High (Gemini 1.5 Flash)
- **Citation Accuracy**: High (direct chunk references)

---

## 🔮 Future Enhancements

### Phase 1 - Near Term
- [ ] React UI for RAG document upload
- [ ] Real-time financial API integration (Alpha Vantage, Yahoo Finance)
- [ ] User authentication system
- [ ] Conversation history for RAG queries
- [ ] Enhanced data visualization (charts, graphs)

### Phase 2 - Medium Term
- [ ] Database storage (PostgreSQL/MongoDB) instead of CSV
- [ ] Multi-document comparison in RAG
- [ ] Batch PDF processing
- [ ] Table and chart extraction from PDFs
- [ ] Email notifications for research updates
- [ ] Document filtering by date/company

### Phase 3 - Advanced
- [ ] Fine-tuned embeddings for financial domain
- [ ] Graph-based knowledge retrieval
- [ ] Multi-modal analysis (text + images from PDFs)
- [ ] Real-time document indexing
- [ ] Advanced caching with Redis
- [ ] CI/CD pipeline with automated testing
- [ ] Docker containerization
- [ ] Cloud deployment (AWS/GCP/Azure)

---

## 🐛 Troubleshooting

### Common Issues

#### Backend Won't Start
**Problem**: `GEMINI_API_KEY not set`  
**Solution**: Set environment variable or create `.env` file with your API key

**Problem**: `ModuleNotFoundError`  
**Solution**: Ensure virtual environment is activated and run `pip install -r requirements.txt`

#### RAG System Issues
**Problem**: `RAG system not initialized`  
**Solution**: Verify API key is correct and restart the server

**Problem**: Slow first query  
**Solution**: This is normal! The system downloads the embedding model (~120MB) on first use. Subsequent queries will be fast (2-3s).

**Problem**: ChromaDB errors  
**Solution**: Delete the `chroma_db/` folder and restart the server to reinitialize the database

#### Frontend Issues
**Problem**: CORS errors  
**Solution**: Ensure backend is running and CORS is properly configured in `main_with_rag.py`

**Problem**: `npm install` fails  
**Solution**: Clear npm cache with `npm cache clean --force` and try again

### Getting Help

- **API Documentation**: http://localhost:8000/docs
- **Detailed Setup**: See [RAG_SETUP_GUIDE.md](backend/RAG_SETUP_GUIDE.md)
- **Code Examples**: See [RAG_USAGE_EXAMPLES.md](backend/RAG_USAGE_EXAMPLES.md)

---

## ✅ Testing

### Manual Testing Checklist

**Research Aggregator:**
- [ ] Search for a company (e.g., "Tesla", "TSLA")
- [ ] Verify consensus view displays
- [ ] Check conflicting opinions appear
- [ ] Confirm confidence score is between 0-1
- [ ] Verify key risks are listed
- [ ] Test DOCX export functionality

**RAG Q&A System:**
- [ ] Check health endpoint: `GET /api/rag/health`
- [ ] Upload a test PDF
- [ ] Verify document appears in list
- [ ] Ask 3-5 different questions
- [ ] Verify answers have source citations
- [ ] Test document deletion
- [ ] Try reset endpoint

**Integration:**
- [ ] Verify both systems work simultaneously
- [ ] Check API documentation is accessible
- [ ] Test error handling with invalid inputs

### Automated Testing
See [TEST_PLAN.md](TEST_PLAN.md) for comprehensive testing strategy.

---

## 📊 System Capabilities

### Document Processing
✅ PDF text extraction with page numbers  
✅ Automatic text chunking (1000 chars, 200 overlap)  
✅ Metadata preservation  
✅ Multi-document support  
✅ Error handling for corrupted files  

### Search & Retrieval
✅ Semantic similarity search  
✅ Relevance scoring (0-1 scale)  
✅ Configurable result count (1-10)  
✅ Fast retrieval (<1 second)  
✅ Context-aware ranking  

### Answer Generation
✅ Context-aware responses  
✅ Source citations with page numbers  
✅ Confidence scores  
✅ Professional financial tone  
✅ Handles complex queries  

---

## 💡 Portfolio & Interview Tips

### When Discussing This Project

**"What did you build?"**
> "I built a dual-purpose financial analysis platform. The first component aggregates investment research from multiple sources and synthesizes consensus views, conflicts, and risks using AI. The second component is a RAG-based document Q&A system where users can upload financial PDFs and ask natural language questions, getting cited answers from Google Gemini."

**"Why these technologies?"**
> "I chose FastAPI for its high performance and excellent async support. For the RAG system, I used Google Gemini's free tier which provides quality responses, ChromaDB for local vector storage without external dependencies, and LangChain as it's the industry standard for RAG. The entire system costs $0 to run while delivering production-quality results."

**"How does the RAG system work?"**
> "When users upload a PDF, it's processed into chunks and embedded using sentence-transformers. These embeddings are stored in ChromaDB. When users ask questions, we perform semantic search to find relevant chunks, pass them as context to Gemini, and return answers with source citations including page numbers and relevance scores."

### Technical Skills Demonstrated
✅ Full-stack development (React + FastAPI)  
✅ RAG (Retrieval-Augmented Generation) implementation  
✅ LLM integration (Google Gemini API)  
✅ Vector databases & semantic search (ChromaDB)  
✅ Document processing pipelines  
✅ RESTful API design  
✅ Asynchronous programming  
✅ Error handling & logging  
✅ Financial domain knowledge  
✅ Cost-conscious architecture decisions  

---

## 📄 License

MIT License - Feel free to use this project for personal or commercial purposes.

---

## 🙏 Acknowledgments

- **Google** - Free Gemini API for LLM capabilities
- **LangChain** - Excellent RAG framework
- **ChromaDB** - Efficient vector database
- **FastAPI** - Modern Python web framework
- **React** - Powerful frontend library
- **Anthropic Claude** - Development assistance

---

## 📧 Contact & Support

### Resources
- **API Documentation**: http://localhost:8000/docs
- **Gemini API Docs**: https://ai.google.dev/docs
- **LangChain Docs**: https://docs.langchain.com
- **ChromaDB Docs**: https://docs.trychroma.com
- **FastAPI Docs**: https://fastapi.tiangolo.com

### Feedback
If you encounter issues or have suggestions, please:
1. Check the troubleshooting section above
2. Review relevant documentation files
3. Create an issue on GitHub

---

## 🎉 Quick Start Summary

```bash
# 1. Get Gemini API Key
Visit: https://aistudio.google.com/app/apikey

# 2. Clone & Setup Backend
git clone <repository-url>
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt

# 3. Configure API Key
echo "GEMINI_API_KEY=your_key_here" > .env

# 4. Run Backend
python -m uvicorn main_with_rag:app --reload --port 8000

# 5. Setup Frontend (new terminal)
cd React/my-app
npm install
npm start

# 6. Access Application
Frontend: http://localhost:3000
API Docs: http://localhost:8000/docs
```

---

**Built with ❤️ for financial analysis and research**

**Total Development Time**: ~40 hours  
**Total Cost**: $0.00  
**Value**: Immeasurable! 🚀

---

⭐ **Star this repository if you find it useful!**
