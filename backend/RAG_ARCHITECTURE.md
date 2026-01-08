# 🏗️ RAG System Architecture

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                           │
│  (React Frontend / Postman / Python Client / CLI)               │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ HTTP Requests
                         │
┌────────────────────────▼────────────────────────────────────────┐
│                      FASTAPI BACKEND                             │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Original Endpoints                          │  │
│  │  • POST /api/research (Investment synthesis)             │  │
│  │  • GET  /api/health                                      │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              NEW RAG Endpoints                           │  │
│  │  • POST /api/rag/upload    (Upload PDFs)                 │  │
│  │  • POST /api/rag/query     (Ask questions)               │  │
│  │  • GET  /api/rag/documents (List documents)              │  │
│  │  • DELETE /api/rag/documents/{id} (Delete)               │  │
│  │  • POST /api/rag/reset     (Reset vector store)          │  │
│  │  • GET  /api/rag/health    (Check RAG status)            │  │
│  └──────────────────────────────────────────────────────────┘  │
│                                                                  │
└────────────┬──────────────────────────┬────────────────────────┘
             │                          │
             │                          │
    ┌────────▼──────────┐      ┌────────▼────────────┐
    │  Original System  │      │   RAG System        │
    │  (CSV + OpenAI)   │      │   (NEW!)            │
    └───────────────────┘      └─────────────────────┘
                                        │
                        ┌───────────────┼──────────────┐
                        │               │              │
            ┌───────────▼──────┐ ┌──────▼──────┐ ┌───▼────────┐
            │ Document         │ │ Vector      │ │ QA         │
            │ Processor        │ │ Store       │ │ Chain      │
            │                  │ │ Manager     │ │            │
            │ • PDF extraction │ │ • ChromaDB  │ │ • Gemini   │
            │ • Text chunking  │ │ • Embeddings│ │ • Prompts  │
            │ • Metadata       │ │ • Search    │ │ • Context  │
            └──────────────────┘ └─────────────┘ └────────────┘
```

---

## Data Flow Diagram

### 1. Document Upload Flow

```
User uploads PDF
    │
    ▼
FastAPI /api/rag/upload endpoint
    │
    ▼
Save PDF to disk (uploads/)
    │
    ▼
DocumentProcessor.process_pdf()
    │
    ├─► Extract text from PDF (PyPDF2)
    │   └─► Returns: List of pages with metadata
    │
    ├─► Split into chunks (RecursiveCharacterTextSplitter)
    │   └─► Returns: List of Document objects
    │
    ▼
VectorStoreManager.add_documents()
    │
    ├─► Generate embeddings (sentence-transformers)
    │   └─► Model: all-MiniLM-L6-v2 (FREE, local)
    │
    ├─► Store in ChromaDB
    │   └─► Vector + metadata + text
    │
    ▼
Return success response
    └─► Chunks added: N, File size: X bytes
```

---

### 2. Query Flow (RAG Pipeline)

```
User asks question
    │
    ▼
FastAPI /api/rag/query endpoint
    │
    ▼
QAChain.answer_question(query)
    │
    ├─► STEP 1: Retrieve relevant documents
    │   │
    │   └─► VectorStoreManager.similarity_search_with_score()
    │       │
    │       ├─► Embed query (sentence-transformers)
    │       ├─► Search ChromaDB (cosine similarity)
    │       └─► Return top K chunks with scores
    │
    ├─► STEP 2: Format context
    │   │
    │   └─► Combine chunks into context string
    │       └─► Include: filename, page number, content
    │
    ├─► STEP 3: Generate answer
    │   │
    │   └─► Create prompt (context + question)
    │       │
    │       └─► Send to Google Gemini 1.5 Flash
    │           │
    │           └─► Parameters:
    │               • Temperature: 0.3
    │               • Max tokens: 1024
    │               • Model: gemini-1.5-flash
    │
    ├─► STEP 4: Calculate confidence
    │   │
    │   └─► Based on relevance scores
    │       └─► Score = 1 - avg_distance
    │
    ▼
Return QueryResponse
    └─► Answer + Sources + Confidence
```

---

## Component Architecture

### 1. Document Processor (`document_processor.py`)

```python
DocumentProcessor
│
├─► extract_text_from_pdf(pdf_path)
│   └─► Returns: List[Dict] with page content
│
├─► chunk_documents(pages_data)
│   └─► Returns: List[Document] (LangChain format)
│
└─► process_pdf(pdf_path)
    └─► Complete pipeline
        └─► Returns: List[Document] ready for embedding
```

**Responsibilities:**
- PDF text extraction
- Text chunking (1000 chars, 200 overlap)
- Metadata preservation
- Error handling

---

### 2. Vector Store Manager (`vector_store.py`)

```python
VectorStoreManager
│
├─► __init__(persist_directory)
│   └─► Initializes ChromaDB + embeddings
│
├─► add_documents(documents)
│   └─► Embeds and stores documents
│
├─► similarity_search(query, k)
│   └─► Returns top K similar documents
│
├─► similarity_search_with_score(query, k)
│   └─► Returns documents with relevance scores
│
└─► get_collection_stats()
    └─► Returns document count, storage info
```

**Responsibilities:**
- Embedding generation (sentence-transformers)
- Vector storage (ChromaDB)
- Similarity search
- Collection management

---

### 3. QA Chain (`qa_chain.py`)

```python
QAChain
│
├─► __init__(vector_store_manager, gemini_api_key)
│   └─► Initializes Gemini LLM + prompts
│
├─► answer_question(query, max_results)
│   │
│   ├─► Retrieve context
│   ├─► Format prompt
│   ├─► Generate answer (Gemini)
│   └─► Format response with citations
│
└─► batch_answer_questions(queries)
    └─► Process multiple queries
```

**Responsibilities:**
- Query processing
- Context retrieval
- Prompt engineering
- Answer generation
- Source citation

---

## Technology Stack Details

### Backend Framework
```
FastAPI
├─► ASGI server (uvicorn)
├─► Automatic API documentation (Swagger)
├─► Type hints with Pydantic
├─► Async support
└─► CORS middleware
```

### LLM & Embeddings
```
Google Gemini 1.5 Flash (via langchain-google-genai)
├─► FREE tier: 15 req/min, 1500/day
├─► Context: ~30K tokens
├─► Speed: 2-3 seconds
└─► Quality: Excellent for Q&A

sentence-transformers (all-MiniLM-L6-v2)
├─► FREE, runs locally
├─► 384-dimensional embeddings
├─► Size: ~120MB download (one-time)
└─► Speed: <1 second for embedding
```

### Vector Database
```
ChromaDB
├─► Embedded database (no server needed)
├─► Persistent storage
├─► Fast similarity search
├─► Metadata filtering
└─► Local storage (no cloud needed)
```

### Document Processing
```
PyPDF2 + LangChain
├─► PDF text extraction
├─► Page-by-page processing
├─► Recursive text splitting
└─► Metadata preservation
```

---

## Storage Structure

### File System Layout
```
backend/
│
├─── uploads/                    # Uploaded PDFs
│    ├── tesla_q3_2024.pdf
│    ├── apple_10k_2024.pdf
│    └── microsoft_earnings.pdf
│
├─── chroma_db/                  # ChromaDB storage
│    ├── chroma.sqlite3          # SQLite database
│    └── *.parquet              # Vector data
│
├─── rag_system/                 # RAG code
│    ├── __init__.py
│    ├── models.py              # Pydantic schemas
│    ├── document_processor.py  # PDF processing
│    ├── vector_store.py        # ChromaDB ops
│    └── qa_chain.py            # Gemini Q&A
│
└─── main_with_rag.py           # Enhanced FastAPI app
```

---

## API Request/Response Models

### Upload Request
```json
POST /api/rag/upload
Content-Type: multipart/form-data

{
  "file": <binary PDF data>
}
```

### Upload Response
```json
{
  "filename": "tesla_q3_2024.pdf",
  "status": "success",
  "chunks_added": 45,
  "file_size": 234567,
  "upload_time": "2024-01-15T10:30:00"
}
```

### Query Request
```json
POST /api/rag/query
Content-Type: application/json

{
  "query": "What was the revenue in Q3?",
  "max_results": 3
}
```

### Query Response
```json
{
  "query": "What was the revenue in Q3?",
  "answer": "The revenue in Q3 2024 was $25.18 billion...",
  "sources": [
    {
      "filename": "tesla_q3_2024.pdf",
      "page_number": 3,
      "content": "Total revenues of $25.18 billion...",
      "relevance_score": 0.94
    }
  ],
  "confidence_score": 0.91,
  "timestamp": "2024-01-15T14:30:00"
}
```

---

## Security & Best Practices

### API Key Management
```python
# ✅ CORRECT - Environment variable
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# ❌ WRONG - Hardcoded
GEMINI_API_KEY = "AIza..."  # Never do this!
```

### Error Handling
```python
try:
    # Operation
    result = qa_chain.answer_question(query)
except Exception as e:
    logger.error(f"Error: {e}")
    raise HTTPException(status_code=500, detail=str(e))
```

### Input Validation
```python
class QueryRequest(BaseModel):
    query: str = Field(..., min_length=3, max_length=1000)
    max_results: int = Field(default=3, ge=1, le=10)
```

---

## Performance Optimization

### Caching Strategy
```
Embeddings Model: Downloaded once → cached locally
Vector Store: Persistent → no re-indexing needed
Query Results: Could add Redis cache (future)
```

### Chunking Strategy
```
Chunk Size: 1000 characters
- Too small → loses context
- Too large → dilutes relevance
- 1000 is optimal for financial documents

Overlap: 200 characters
- Ensures important info isn't split
- Maintains context across boundaries
```

---

## Scaling Considerations

### Current Limits
- Documents: ~1000s (storage dependent)
- Concurrent Users: ~10 (Gemini free tier)
- Query Speed: 2-3 seconds
- Storage: Local disk only

### To Scale Up
```
Documents (10K+):
└─► Use cloud ChromaDB or Pinecone

Users (100+):
└─► Upgrade to Gemini Pro (paid)
└─► Add request queuing

Speed (<1s):
└─► Use GPU for embeddings
└─► Cache frequent queries

Storage (TB+):
└─► Cloud storage (S3, GCS)
└─► Distributed ChromaDB
```

---

## Monitoring & Logging

### Current Logging
```python
logging.basicConfig(level=logging.INFO)

# Logs track:
- Document processing steps
- Query processing
- Errors and exceptions
- System initialization
```

### Future: Add Metrics
```python
# Track:
- Query latency
- Success/error rates
- Document count over time
- Most queried topics
```

---

## Development Workflow

```
1. Make code changes
   ↓
2. Test locally (uvicorn --reload)
   ↓
3. Test via /docs (Swagger UI)
   ↓
4. Test with Python client
   ↓
5. Commit to Git
```

---

## Deployment Options

### Option 1: Local (Current)
```bash
uvicorn main_with_rag:app --reload
```

### Option 2: Docker
```dockerfile
FROM python:3.11
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["uvicorn", "main_with_rag:app", "--host", "0.0.0.0"]
```

### Option 3: Cloud (Future)
- Heroku
- AWS Lambda + API Gateway
- Google Cloud Run
- Azure Container Instances

---

## Integration Points

### With Existing System
```python
# Original research endpoint - UNCHANGED
@app.post("/api/research")

# New RAG endpoints - ADDED
@app.post("/api/rag/upload")
@app.post("/api/rag/query")
```

### With Frontend (Future)
```javascript
// Upload component
const uploadFile = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await fetch('/api/rag/upload', {
    method: 'POST',
    body: formData
  });
  return response.json();
};

// Query component
const askQuestion = async (query) => {
  const response = await fetch('/api/rag/query', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({query, max_results: 3})
  });
  return response.json();
};
```

---

## Architecture Benefits

✅ **Modular**: Each component is independent  
✅ **Testable**: Easy to unit test each module  
✅ **Scalable**: Can upgrade components individually  
✅ **Maintainable**: Clear separation of concerns  
✅ **Extensible**: Easy to add new features  

---

## Future Enhancements

### Phase 1
- [ ] React UI for document upload/query
- [ ] Conversation history storage
- [ ] Document filtering UI

### Phase 2
- [ ] Multi-document comparison
- [ ] Table extraction from PDFs
- [ ] Export Q&A to reports

### Phase 3
- [ ] Fine-tuned finance embeddings
- [ ] Multi-modal (text + charts)
- [ ] Real-time document streaming

---

**Architecture designed for growth! 🚀**
