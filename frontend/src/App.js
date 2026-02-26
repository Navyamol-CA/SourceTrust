import React, { useState } from "react";
import { getSourceByUrl } from "./api/api";
import ResultCard from "./components/ResultCard";

function App() {
  const [urlInput, setUrlInput] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSourceByUrl = async () => {
    if (!urlInput) return;
    
    setLoading(true);
    try {
      const res = await getSourceByUrl(urlInput, 5);
      setResult(res);
    } catch (error) {
      setResult({ error: "Failed to analyze source. Please try again." });
    } finally {
      setLoading(false);
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      handleSourceByUrl();
    }
  }

  return (
    <div className="container-fluid bg-light min-vh-100">
      <div className="container py-5">
        {/* Header */}
        <div className="text-center mb-5">
          <h1 className="display-4 fw-bold text-primary">
            🔍 SourceTrust
          </h1>
          <p className="lead text-muted">
            AI-Powered Source Credibility Analysis System
          </p>
          <div className="row justify-content-center">
            <div className="col-md-8">
              <div className="card shadow-sm">
                <div className="card-body">
                  <h5 className="card-title mb-3">
                    📊 Analyze Source Credibility
                  </h5>
                  <p className="text-muted mb-4">
                    Enter a source URL (news site, blog, or social media page) to get an AI-powered credibility assessment.
                  </p>
                  
                  <div className="input-group mb-3">
                    <input
                      type="url"
                      className="form-control form-control-lg"
                      value={urlInput}
                      onChange={(e) => setUrlInput(e.target.value)}
                      onKeyPress={handleKeyPress}
                      placeholder="https://example.com"
                      aria-label="Source URL"
                    />
                    <button 
                      className="btn btn-primary btn-lg" 
                      onClick={handleSourceByUrl}
                      disabled={loading}
                    >
                      {loading ? (
                        <>
                          <span className="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span>
                          Analyzing...
                        </>
                      ) : (
                        <>
                          🔍 Analyze Source
                        </>
                      )}
                    </button>
                  </div>
                  
                  {/* Sample URLs for testing */}
                  <div className="mt-3">
                    <small className="text-muted">Try these examples:</small>
                    <div className="d-flex flex-wrap gap-2 mt-2">
                      <button 
                        className="btn btn-outline-secondary btn-sm"
                        onClick={() => setUrlInput("https://www.bbc.com/news")}
                      >
                        BBC News
                      </button>
                      <button 
                        className="btn btn-outline-secondary btn-sm"
                        onClick={() => setUrlInput("https://www.theguardian.com/world")}
                      >
                        Guardian
                      </button>
                      <button 
                        className="btn btn-outline-secondary btn-sm"
                        onClick={() => setUrlInput("https://www.reuters.com/world")}
                      >
                        Reuters
                      </button>
                      <button 
                        className="btn btn-outline-secondary btn-sm"
                        onClick={() => setUrlInput("https://timesofindia.indiatimes.com")}
                      >
                        Times of India
                      </button>
                      <button 
                        className="btn btn-outline-secondary btn-sm"
                        onClick={() => setUrlInput("https://www.hindustantimes.com")}
                      >
                        Hindustan Times
                      </button>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Results Section */}
        <div className="row justify-content-center">
          <div className="col-md-10">
            <ResultCard result={result} />
          </div>
        </div>

        {/* Footer */}
        <div className="text-center mt-5 text-muted">
          <small>
            SourceTrust MCA Project • AI-Powered Credibility Assessment
          </small>
        </div>
      </div>
    </div>
  );
}

export default App;
