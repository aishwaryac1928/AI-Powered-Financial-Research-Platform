# 🚀 RAG Q&A System Setup Guide

## 📋 Complete Setup Instructions

Your **Financial Research Q&A Assistant** is now built and integrated with your existing project!

---

## 🎯 What You Got

✅ **100% FREE RAG System** - No costs, ever!  
✅ **Google Gemini 1.5 Flash** - Fast, high-quality answers  
✅ **ChromaDB** - Local vector database  
✅ **PDF Processing** - Upload financial reports, earnings calls  
✅ **Cited Answers** - Get answers with source references  
✅ **FastAPI Integration** - Works with your existing backend  

---

## 📦 Step 1: Get Your FREE Google Gemini API Key

### Option A: Via Google AI Studio (Recommended)
1. Go to: https://aistudio.google.com/app/apikey
2. Click **"Get API Key"** or **"Create API Key"**
3. Sign in with your Google account
4. Click **"Create API Key in New Project"**
5. Copy your API key (starts with `AIza...`)

### Option B: Via Google Cloud Console
1. Go to: https://console.cloud.google.com/
2. Enable "Generative Language API"
3. Create credentials → API Key
4. Copy your API key

⚠️ **IMPORTANT**: Keep this key safe! Don't share it or commit it to Git.

---

## 🛠️ Step 2: Install Dependencies

Open your terminal in the backend folder:

```bash
cd C:\Users\aishwaryac\dev\Smart-Investment-Research-Aggregator-main\backend
```

Install all dependencies:

```bash
pip install -r requirements.txt
```

This will install:
- LangChain (RAG framework)
- Google Gemini SDK
- ChromaDB (vector database)
- Sentence-transformers (embeddings)
- PyPDF2 (PDF processing)

**Installation time**: ~2-3 minutes

---

## 🔑 Step 3: Set Your API Key

### Windows (PowerShell):
```powershell
$env:GEMINI_API_KEY="YOUR_API_KEY_HERE"
```

### Windows (Command Prompt):
```cmd
set GEMINI_API_KEY=YOUR_API_KEY_HERE
```

### Linux/Mac:
```bash
export GEMINI_API_KEY="YOUR_API_KEY_HERE"
```

### Permanent Setup (Recommended):

**Create a `.env` file in the backend folder:**

```bash
# backend/.env
GEMINI_API_KEY=your_actual_api_key_here
```

Then install python-dotenv:
```bash
pip install python-dotenv
```

---

## 🚀 Step 4: Run the Enhanced Backend

```bash
cd backend
python -m uvicorn main_with_rag:app --reload --port 8000
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     ✅ RAG system initialized successfully!
```

---

## ✅ Step 5: Test the System

### Test 1: Health Check
Open your browser and go to:
```
http://localhost:8000/api/rag/health
```

You should see:
```json
{
  "status": "healthy",
  "rag_system": "initialized",
  "vector_store": "operational",
  "documents_count": 0,
  "gemini_model": "gemini-1.5-flash"
}
```

### Test 2: Upload a PDF

Using Postman or curl:

```bash
curl -X POST http://localhost:8000/api/rag/upload \
  -F "file=@/path/to/your/financial_report.pdf"
```

### Test 3: Ask a Question

```bash
curl -X POST http://localhost:8000/api/rag/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What was the revenue in Q3?",
    "max_results": 3
  }'
```

---

## 📊 API Endpoints Overview

### Original Research Endpoints (Existing)
- `POST /api/research` - Research synthesis

### NEW RAG Endpoints
- `GET /api/rag/health` - Check RAG system status
- `POST /api/rag/upload` - Upload PDF documents
- `POST /api/rag/query` - Ask questions
- `GET /api/rag/documents` - List uploaded documents
- `DELETE /api/rag/documents/{filename}` - Delete a document
- `POST /api/rag/reset` - Reset vector store

---

## 🧪 Testing with Sample Documents

### Download Free Sample Financial Reports:
1. **Tesla Earnings**: https://ir.tesla.com/_flysystem/s3/sec/000095017023001409/tsla-20221231-gen.pdf
2. **Apple 10-K**: https://www.sec.gov/cgi-bin/viewer?action=view&cik=320193&accession_number=0000320193-23-000077&xbrl_type=v
3. **Microsoft Annual Report**: Search on investor.microsoft.com

### Example Questions to Ask:
- "What was the total revenue for the year?"
- "What are the key risk factors mentioned?"
- "Summarize the company's growth strategy"
- "What was the operating cash flow?"
- "What guidance did management provide?"

---

## 🐛 Troubleshooting

### Issue: "GEMINI_API_KEY not set"
**Solution**: Set the environment variable (Step 3)

### Issue: "RAG system not initialized"
**Solution**: 
1. Check your API key is correct
2. Check your internet connection
3. Restart the server

### Issue: "Only PDF files are supported"
**Solution**: Currently only PDFs work. Convert other formats to PDF first.

### Issue: ChromaDB errors
**Solution**: Delete the `chroma_db` folder and restart

### Issue: Slow responses
**Solution**: 
- First query is slower (downloads embedding model)
- Subsequent queries are fast (~2-3 seconds)
- Gemini free tier is fast enough for good UX

---

## 📈 Usage Limits (Free Tier)

### Google Gemini Free Tier:
- ✅ **15 requests per minute** (RPM)
- ✅ **1,500 requests per day** (RPD)
- ✅ **1 million tokens per day**

**This is MORE than enough for personal/portfolio projects!**

For a typical Q&A:
- **~500 tokens per query** (context + answer)
- **You can make ~2,000 queries per day for FREE**

---

## 🎓 Next Steps

### Enhance Your System:
1. **Add a React UI** - Create a frontend for document uploads
2. **Conversation History** - Store Q&A history in a database
3. **Multi-document Search** - Filter by document/date
4. **Export Answers** - Download Q&A as PDF/CSV
5. **Add Charts** - Visualize financial data from answers

### Show It Off:
1. **Upload 3-5 financial reports** (earnings, 10-K, research)
2. **Test with realistic questions**
3. **Screenshot the results with citations**
4. **Add to your portfolio/GitHub**

---

## 🎉 You're All Set!

Your system is now:
- ✅ **100% FREE** - No costs
- ✅ **Fully functional** - Ready for use
- ✅ **Portfolio-ready** - Professional quality
- ✅ **Interview-ready** - Shows RAG, LLM, API skills

---

## 📧 Questions?

Check the API documentation:
```
http://localhost:8000/docs
```

This provides interactive API documentation (SwaggerUI) where you can test all endpoints!

---

**Good luck! 🚀**
