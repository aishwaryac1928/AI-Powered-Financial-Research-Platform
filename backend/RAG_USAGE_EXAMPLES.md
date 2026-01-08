# 📖 RAG System Usage Examples

## Complete Examples for Testing Your Financial Q&A Assistant

---

## 🎯 Example 1: Basic Q&A Flow

### Step 1: Upload a PDF
```python
import requests

# Upload endpoint
url = "http://localhost:8000/api/rag/upload"

# Replace with your actual PDF path
file_path = "C:/Users/aishwaryac/Documents/tesla_earnings_q3_2024.pdf"

with open(file_path, 'rb') as f:
    files = {'file': f}
    response = requests.post(url, files=files)
    
print(response.json())
# Output:
# {
#   "filename": "tesla_earnings_q3_2024.pdf",
#   "status": "success",
#   "chunks_added": 45,
#   "file_size": 234567,
#   "upload_time": "2024-01-15T10:30:00"
# }
```

### Step 2: Ask a Question
```python
import requests
import json

url = "http://localhost:8000/api/rag/query"

query_data = {
    "query": "What was Tesla's revenue in Q3 2024?",
    "max_results": 3
}

response = requests.post(url, json=query_data)
result = response.json()

print(f"Question: {result['query']}")
print(f"Answer: {result['answer']}")
print(f"Confidence: {result['confidence_score']}")
print(f"\nSources ({len(result['sources'])}):")

for i, source in enumerate(result['sources'], 1):
    print(f"\n{i}. {source['filename']} (Page {source['page_number']})")
    print(f"   Relevance: {source['relevance_score']}")
    print(f"   Excerpt: {source['content'][:200]}...")
```

---

## 🎯 Example 2: Upload Multiple Documents

```python
import requests
from pathlib import Path

# Directory with your PDFs
pdf_dir = Path("C:/Users/aishwaryac/Documents/financial_reports")

upload_url = "http://localhost:8000/api/rag/upload"

uploaded_files = []

for pdf_file in pdf_dir.glob("*.pdf"):
    print(f"Uploading: {pdf_file.name}")
    
    with open(pdf_file, 'rb') as f:
        files = {'file': f}
        response = requests.post(upload_url, files=files)
        
        if response.status_code == 200:
            result = response.json()
            uploaded_files.append(result)
            print(f"✅ Success: {result['chunks_added']} chunks added")
        else:
            print(f"❌ Failed: {response.text}")

print(f"\n📊 Total uploaded: {len(uploaded_files)} documents")
```

---

## 🎯 Example 3: Batch Questions

```python
import requests

# List of questions to ask
questions = [
    "What was the total revenue?",
    "What are the main risk factors?",
    "What is the company's growth strategy?",
    "What was the operating margin?",
    "What guidance did management provide for next quarter?"
]

query_url = "http://localhost:8000/api/rag/query"

results = []

for question in questions:
    print(f"\n❓ Question: {question}")
    
    response = requests.post(query_url, json={
        "query": question,
        "max_results": 2
    })
    
    if response.status_code == 200:
        result = response.json()
        print(f"✅ Answer: {result['answer'][:200]}...")
        print(f"   Confidence: {result['confidence_score']}")
        results.append(result)
    else:
        print(f"❌ Error: {response.text}")

# Save results to file
import json
with open("qa_results.json", 'w') as f:
    json.dump(results, f, indent=2)
```

---

## 🎯 Example 4: Check System Status

```python
import requests

# Health check
health_url = "http://localhost:8000/api/rag/health"
response = requests.get(health_url)

status = response.json()
print("🔍 RAG System Status:")
print(f"  Status: {status['status']}")
print(f"  Documents: {status['documents_count']}")
print(f"  Model: {status['gemini_model']}")

# List uploaded documents
docs_url = "http://localhost:8000/api/rag/documents"
response = requests.get(docs_url)

docs = response.json()
print(f"\n📚 Uploaded Documents ({docs['total_count']}):")

for doc in docs['documents']:
    print(f"  • {doc['filename']}")
    print(f"    Size: {doc['file_size']:,} bytes")
    print(f"    Uploaded: {doc['upload_time']}")
```

---

## 🎯 Example 5: Financial Analysis Queries

### Revenue Analysis
```python
queries = {
    "revenue_growth": "What was the year-over-year revenue growth rate?",
    "revenue_breakdown": "Break down revenue by segment or product line",
    "revenue_trend": "What is the revenue trend over the past quarters?",
}

for key, query in queries.items():
    response = requests.post(
        "http://localhost:8000/api/rag/query",
        json={"query": query, "max_results": 3}
    )
    result = response.json()
    print(f"\n{key.upper()}")
    print(f"Answer: {result['answer']}")
```

### Risk Analysis
```python
risk_queries = [
    "What are the top 3 risk factors mentioned?",
    "Are there any regulatory risks discussed?",
    "What market risks does the company face?",
    "Are there any operational risks mentioned?"
]

for query in risk_queries:
    response = requests.post(
        "http://localhost:8000/api/rag/query",
        json={"query": query}
    )
    result = response.json()
    print(f"\nQ: {query}")
    print(f"A: {result['answer'][:300]}...")
```

---

## 🎯 Example 6: Compare Multiple Companies

```python
# After uploading reports from Tesla, Apple, Microsoft

companies = ["Tesla", "Apple", "Microsoft"]
question_template = "What was {}'s revenue in the most recent quarter?"

for company in companies:
    query = question_template.format(company)
    
    response = requests.post(
        "http://localhost:8000/api/rag/query",
        json={"query": query, "max_results": 2}
    )
    
    result = response.json()
    print(f"\n{company}:")
    print(f"  {result['answer']}")
    print(f"  Confidence: {result['confidence_score']}")
```

---

## 🎯 Example 7: Export Q&A to CSV

```python
import requests
import csv
from datetime import datetime

# Ask multiple questions
questions = [
    "What was the revenue?",
    "What was the net income?",
    "What is the debt-to-equity ratio?",
    "What guidance was provided?"
]

query_url = "http://localhost:8000/api/rag/query"

# Collect results
qa_data = []

for question in questions:
    response = requests.post(query_url, json={"query": question})
    result = response.json()
    
    qa_data.append({
        "timestamp": result['timestamp'],
        "question": question,
        "answer": result['answer'],
        "confidence": result['confidence_score'],
        "sources": len(result['sources'])
    })

# Export to CSV
csv_filename = f"qa_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"

with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=qa_data[0].keys())
    writer.writeheader()
    writer.writerows(qa_data)

print(f"✅ Exported {len(qa_data)} Q&A pairs to {csv_filename}")
```

---

## 🎯 Example 8: Interactive CLI

```python
import requests

def interactive_qa():
    """Simple interactive Q&A session"""
    
    print("🤖 Financial Q&A Assistant")
    print("=" * 50)
    print("Type your questions (or 'quit' to exit)\n")
    
    query_url = "http://localhost:8000/api/rag/query"
    
    while True:
        question = input("❓ You: ").strip()
        
        if question.lower() in ['quit', 'exit', 'q']:
            print("Goodbye! 👋")
            break
        
        if not question:
            continue
        
        try:
            response = requests.post(
                query_url,
                json={"query": question, "max_results": 3},
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"\n🤖 Assistant: {result['answer']}")
                print(f"📊 Confidence: {result['confidence_score']}")
                print(f"📚 Sources: {len(result['sources'])} documents\n")
            else:
                print(f"❌ Error: {response.text}\n")
                
        except Exception as e:
            print(f"❌ Error: {e}\n")

if __name__ == "__main__":
    interactive_qa()
```

---

## 🎯 Example 9: Delete Documents

```python
import requests

# List all documents
docs_url = "http://localhost:8000/api/rag/documents"
response = requests.get(docs_url)
docs = response.json()

print(f"📚 Found {docs['total_count']} documents:")
for i, doc in enumerate(docs['documents'], 1):
    print(f"  {i}. {doc['filename']}")

# Delete a specific document
filename_to_delete = "old_report.pdf"
delete_url = f"http://localhost:8000/api/rag/documents/{filename_to_delete}"

response = requests.delete(delete_url)
print(f"\n{response.json()}")
```

---

## 🎯 Example 10: Reset Vector Store

```python
import requests

# WARNING: This deletes ALL embeddings!
print("⚠️  This will delete all document embeddings!")
confirm = input("Type 'YES' to confirm: ")

if confirm == "YES":
    reset_url = "http://localhost:8000/api/rag/reset"
    response = requests.post(reset_url)
    print(response.json())
else:
    print("❌ Operation cancelled")
```

---

## 📊 Example Output

```python
# Example of a complete Q&A response:
{
  "query": "What was Tesla's revenue in Q3 2024?",
  "answer": "Tesla's revenue in Q3 2024 was $25.18 billion, representing a 7.8% increase compared to Q3 2023. This growth was primarily driven by increased vehicle deliveries and energy storage deployments.",
  "sources": [
    {
      "filename": "tesla_q3_2024_earnings.pdf",
      "page_number": 3,
      "content": "Total revenues increased to $25.18 billion in Q3 2024, up 7.8% YoY...",
      "relevance_score": 0.94
    },
    {
      "filename": "tesla_q3_2024_earnings.pdf", 
      "page_number": 5,
      "content": "Automotive revenues were $20.02 billion, with energy generation and storage at $2.38 billion...",
      "relevance_score": 0.87
    }
  ],
  "confidence_score": 0.91,
  "timestamp": "2024-01-15T14:30:00"
}
```

---

## 🎓 Pro Tips

1. **Start Simple**: Test with 1-2 documents first
2. **Clear Questions**: Be specific in your queries
3. **Check Sources**: Always verify the citations
4. **Experiment**: Try different question phrasings
5. **Batch Upload**: Process multiple PDFs at once for efficiency

---

## 📚 Sample Financial Questions Library

### Earnings & Revenue
- "What was the total revenue for the quarter/year?"
- "How did revenue compare to the previous period?"
- "What are the main revenue drivers?"
- "Break down revenue by segment"

### Profitability
- "What was the net income?"
- "What is the operating margin?"
- "What was the gross profit?"
- "How did profitability change YoY?"

### Cash Flow
- "What was the operating cash flow?"
- "How much cash did the company generate?"
- "What are the main uses of cash?"

### Guidance & Outlook
- "What guidance did management provide?"
- "What are the company's growth targets?"
- "What is the outlook for next quarter?"

### Risks
- "What are the key risk factors?"
- "Are there regulatory concerns?"
- "What market risks exist?"

### Strategy
- "What is the company's growth strategy?"
- "What are the key initiatives?"
- "What investments is the company making?"

---

**Happy querying! 🚀**
