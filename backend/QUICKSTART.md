# 🚀 Quick Start - RAG Q&A System

## Get Started in 5 Minutes!

---

## Step 1: Get Gemini API Key (2 minutes)

1. Go to: https://aistudio.google.com/app/apikey
2. Click "Create API Key"
3. Copy your key (starts with `AIza...`)

---

## Step 2: Install Dependencies (2 minutes)

```bash
cd backend
pip install -r requirements.txt
```

---

## Step 3: Set API Key

**Windows (PowerShell):**
```powershell
$env:GEMINI_API_KEY="YOUR_API_KEY_HERE"
```

**Mac/Linux:**
```bash
export GEMINI_API_KEY="YOUR_API_KEY_HERE"
```

---

## Step 4: Run Server

```bash
python -m uvicorn main_with_rag:app --reload --port 8000
```

---

## Step 5: Test It!

Open browser: http://localhost:8000/api/rag/health

Should see:
```json
{
  "status": "healthy",
  "rag_system": "initialized"
}
```

---

## Quick Test with Python

```python
import requests

# Test upload
with open("your_document.pdf", 'rb') as f:
    files = {'file': f}
    r = requests.post("http://localhost:8000/api/rag/upload", files=files)
    print(r.json())

# Test query
r = requests.post(
    "http://localhost:8000/api/rag/query",
    json={"query": "What is the main topic of this document?"}
)
print(r.json()['answer'])
```

---

## 🎉 That's It!

You now have a fully functional RAG Q&A system!

**Next Steps:**
- Upload financial PDFs
- Ask questions
- Get cited answers
- See RAG_USAGE_EXAMPLES.md for more

**Need Help?**
- Check RAG_SETUP_GUIDE.md for detailed instructions
- Check http://localhost:8000/docs for API docs

---

## 📁 Project Structure

```
backend/
├── rag_system/              # RAG components
│   ├── __init__.py
│   ├── models.py            # Pydantic models
│   ├── document_processor.py # PDF processing
│   ├── vector_store.py      # ChromaDB
│   └── qa_chain.py          # Gemini Q&A
├── uploads/                 # Uploaded PDFs
├── chroma_db/              # Vector store data
├── main_with_rag.py        # Enhanced FastAPI app
├── requirements.txt        # All dependencies
└── RAG_*.md               # Documentation
```

---

## 🐛 Common Issues

**"RAG system not initialized"**
→ Set GEMINI_API_KEY environment variable

**"Only PDF files supported"**  
→ Convert your document to PDF first

**Slow first query**
→ Normal! Downloads embedding model (~300MB) once

---

## 💡 Quick Tips

1. **Upload**: Use financial reports, earnings calls, 10-Ks
2. **Ask**: Be specific with questions
3. **Check**: Always verify source citations
4. **Explore**: Try the interactive API docs at /docs

---

**Ready to impress in interviews? 🚀**

This shows:
- ✅ RAG implementation
- ✅ LLM integration
- ✅ API design
- ✅ Vector databases
- ✅ Production-ready code
