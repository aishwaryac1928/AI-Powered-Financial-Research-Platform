import React, { useState } from "react";
import { saveAs } from "file-saver";
import { Document, Packer, Paragraph } from "docx";
import "./App.css";

function App() {
  // Tab management
  const [activeTab, setActiveTab] = useState("research");

  // Research state
  const [company, setCompany] = useState("");
  const [ticker, setTicker] = useState("");
  const [brief, setBrief] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // RAG state
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploadStatus, setUploadStatus] = useState("");
  const [uploadLoading, setUploadLoading] = useState(false);
  const [query, setQuery] = useState("");
  const [answer, setAnswer] = useState(null);
  const [queryLoading, setQueryLoading] = useState(false);
  const [documents, setDocuments] = useState([]);
  const [ragHealth, setRagHealth] = useState(null);

  // =============================
  // Research Functions
  // =============================
  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError("");
    setBrief(null);

    try {
      const response = await fetch("/api/research", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ company, ticker }),
      });

      if (!response.ok) {
        const err = await response.json();
        throw new Error(err.detail || "Something went wrong");
      }

      const data = await response.json();
      setBrief(data.brief);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleExport = () => {
    if (!brief) return;

    const doc = new Document({
      sections: [
        {
          children: [
            new Paragraph({ text: "Research Brief", heading: "Heading1" }),
            new Paragraph({ text: `Company: ${company} (${ticker})`, spacing: { after: 300 } }),

            new Paragraph({ text: "Consensus View", heading: "Heading2" }),
            new Paragraph(brief.consensus_view),

            new Paragraph({ text: "Conflicting Opinions", heading: "Heading2" }),
            ...brief.conflicting_opinions.map(
              (item) => new Paragraph({ text: `• ${item}` })
            ),

            new Paragraph({ text: "Confidence Score", heading: "Heading2" }),
            new Paragraph(String(brief.confidence_score)),

            new Paragraph({ text: "Key Risks", heading: "Heading2" }),
            ...brief.key_risks.map(
              (risk) => new Paragraph({ text: `• ${risk}` })
            ),
          ],
        },
      ],
    });

    Packer.toBlob(doc).then((blob) => {
      saveAs(blob, `${company}_${ticker}_ResearchBrief.docx`);
    });
  };

  // =============================
  // RAG Functions
  // =============================
  const checkRagHealth = async () => {
    try {
      const response = await fetch("/api/rag/health");
      const data = await response.json();
      setRagHealth(data);
    } catch (err) {
      console.error("Failed to check RAG health:", err);
    }
  };

  const loadDocuments = async () => {
    try {
      const response = await fetch("/api/rag/documents");
      const data = await response.json();
      setDocuments(data.documents || []);
    } catch (err) {
      console.error("Failed to load documents:", err);
    }
  };

  React.useEffect(() => {
    if (activeTab === "rag") {
      checkRagHealth();
      loadDocuments();
    }
  }, [activeTab]);

  const handleFileSelect = (e) => {
    const file = e.target.files[0];
    if (file && file.type === "application/pdf") {
      setSelectedFile(file);
      setUploadStatus("");
    } else {
      setUploadStatus("Please select a PDF file");
      setSelectedFile(null);
    }
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setUploadStatus("Please select a file first");
      return;
    }

    setUploadLoading(true);
    setUploadStatus("");

    try {
      const formData = new FormData();
      formData.append("file", selectedFile);

      const response = await fetch("/api/rag/upload", {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        const err = await response.json();
        throw new Error(err.detail || "Upload failed");
      }

      const data = await response.json();
      setUploadStatus(`✅ Successfully uploaded! Processed ${data.chunks_added} chunks.`);
      setSelectedFile(null);
      loadDocuments(); // Refresh document list
    } catch (err) {
      setUploadStatus(`❌ Error: ${err.message}`);
    } finally {
      setUploadLoading(false);
    }
  };

  const handleQuery = async (e) => {
    e.preventDefault();
    if (!query.trim()) return;

    setQueryLoading(true);
    setAnswer(null);
    setError("");

    try {
      const response = await fetch("/api/rag/query", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query, max_results: 3 }),
      });

      if (!response.ok) {
        const err = await response.json();
        throw new Error(err.detail || "Query failed");
      }

      const data = await response.json();
      setAnswer(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setQueryLoading(false);
    }
  };

  const deleteDocument = async (filename) => {
    if (!window.confirm(`Delete ${filename}?`)) return;

    try {
      const response = await fetch(`/api/rag/documents/${filename}`, {
        method: "DELETE",
      });

      if (response.ok) {
        loadDocuments();
        setUploadStatus(`✅ Deleted ${filename}`);
      }
    } catch (err) {
      setUploadStatus(`❌ Failed to delete: ${err.message}`);
    }
  };

  // =============================
  // Render
  // =============================
  return (
    <div className="App">
      <h1>Smart Investment Research Aggregator</h1>
      
      {/* Tab Navigation */}
      <div className="tab-container">
        <button
          className={`tab ${activeTab === "research" ? "active" : ""}`}
          onClick={() => setActiveTab("research")}
        >
          📊 Investment Research
        </button>
        <button
          className={`tab ${activeTab === "rag" ? "active" : ""}`}
          onClick={() => setActiveTab("rag")}
        >
          📄 PDF Q&A System
        </button>
      </div>

      {/* Research Tab */}
      {activeTab === "research" && (
        <div className="tab-content">
          <p className="tab-description">
            Analyze investment research for any company using AI-powered synthesis
          </p>
          
          <form onSubmit={handleSubmit}>
            <input
              type="text"
              placeholder="Company Name"
              value={company}
              onChange={(e) => setCompany(e.target.value)}
              required
            />
            <input
              type="text"
              placeholder="Ticker"
              value={ticker}
              onChange={(e) => setTicker(e.target.value)}
              required
            />
            <button type="submit" disabled={loading}>
              {loading ? "Analyzing..." : "Get Research Brief"}
            </button>
          </form>

          {loading && <p className="loading">🔍 Analyzing research data...</p>}
          {error && <p className="error">{error}</p>}

          {brief && (
            <div className="brief-result">
              <h2>Consensus View</h2>
              <p>{brief.consensus_view}</p>

              <h2>Conflicting Opinions</h2>
              <ul>
                {brief.conflicting_opinions.map((item, idx) => (
                  <li key={idx}>{item}</li>
                ))}
              </ul>

              <h2>Confidence Score</h2>
              <p className="confidence-score">{brief.confidence_score}</p>

              <h2>Key Risks</h2>
              <ul>
                {brief.key_risks.map((risk, idx) => (
                  <li key={idx}>{risk}</li>
                ))}
              </ul>

              <button className="export-btn" onClick={handleExport}>
                📥 Export as DOCX
              </button>
            </div>
          )}
        </div>
      )}

      {/* RAG Q&A Tab */}
      {activeTab === "rag" && (
        <div className="tab-content">
          <p className="tab-description">
            Upload financial documents and ask questions with AI-powered answers
          </p>

          {/* System Status */}
          {ragHealth && (
            <div className={`rag-status ${ragHealth.status === "healthy" ? "healthy" : "error"}`}>
              <strong>System Status:</strong> {ragHealth.status === "healthy" ? "✅ Operational" : "⚠️ Unavailable"}
              {ragHealth.documents_count !== undefined && (
                <span> • {ragHealth.documents_count} documents indexed</span>
              )}
            </div>
          )}

          {/* Upload Section */}
          <div className="rag-section upload-section">
            <h2>📤 Upload Document</h2>
            <div className="file-input-container">
              <input
                type="file"
                accept=".pdf"
                onChange={handleFileSelect}
                id="file-upload"
              />
              <label htmlFor="file-upload" className="file-label">
                {selectedFile ? selectedFile.name : "Choose PDF file"}
              </label>
              <button
                onClick={handleUpload}
                disabled={!selectedFile || uploadLoading}
                className="upload-btn"
              >
                {uploadLoading ? "Uploading..." : "Upload"}
              </button>
            </div>
            {uploadStatus && (
              <p className={uploadStatus.startsWith("✅") ? "success" : "error"}>
                {uploadStatus}
              </p>
            )}
          </div>

          {/* Query Section */}
          <div className="rag-section query-section">
            <h2>💬 Ask Questions</h2>
            <form onSubmit={handleQuery}>
              <textarea
                placeholder="Ask a question about your uploaded documents..."
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                rows="3"
                required
              />
              <button type="submit" disabled={queryLoading}>
                {queryLoading ? "Searching..." : "Ask Question"}
              </button>
            </form>

            {queryLoading && <p className="loading">🤔 Analyzing documents...</p>}
            {error && <p className="error">{error}</p>}

            {answer && (
              <div className="answer-result">
                <h3>Answer</h3>
                <p className="answer-text">{answer.answer}</p>

                <h3>Sources</h3>
                {answer.sources && answer.sources.length > 0 ? (
                  <div className="sources">
                    {answer.sources.map((source, idx) => (
                      <div key={idx} className="source-item">
                        <strong>Source {idx + 1}:</strong>
                        <p>{source.content}</p>
                        <small>Relevance: {(source.score * 100).toFixed(1)}%</small>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="no-sources">No sources available</p>
                )}

                {answer.confidence_score !== undefined && (
                  <p className="confidence">
                    Confidence: {(answer.confidence_score * 100).toFixed(0)}%
                  </p>
                )}
              </div>
            )}
          </div>

          {/* Documents List */}
          <div className="rag-section documents-section">
            <h2>📚 Uploaded Documents</h2>
            {documents.length > 0 ? (
              <div className="documents-list">
                {documents.map((doc, idx) => (
                  <div key={idx} className="document-item">
                    <div className="doc-info">
                      <strong>{doc.filename}</strong>
                      <small>{(doc.file_size / 1024).toFixed(1)} KB</small>
                    </div>
                    <button
                      onClick={() => deleteDocument(doc.filename)}
                      className="delete-btn"
                    >
                      🗑️ Delete
                    </button>
                  </div>
                ))}
              </div>
            ) : (
              <p className="no-documents">No documents uploaded yet</p>
            )}
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
