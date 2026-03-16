import React, { useState, useRef, useEffect } from "react";
import {
  getSourceByUrl,
  analyzeSocialUrl,
  analyzeBulkSocialText,
} from "./api/api";
import ResultCard from "./components/ResultCard";

function App() {
  const [urlInput, setUrlInput] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const resultRef = useRef(null);

  const sampleUrls = [
    { label: "BBC News", url: "https://www.bbc.com/news" },
    { label: "Reuters", url: "https://www.reuters.com" },
    { label: "Manorama Online", url: "https://www.manoramaonline.com" },
    { label: "The Hindu", url: "https://www.thehindu.com" },
  ];

  const handleSourceByUrl = async () => {
    if (!urlInput) return;
    setResult(null);
    setError(null);
    setLoading(true);
    try {
      const lowerUrl = urlInput.toLowerCase();
      const socialDomains = ["facebook.com", "instagram.com", "twitter.com", "x.com", "youtube.com"];
      const isSocial = socialDomains.some((d) => lowerUrl.includes(d));
      const res = isSocial ? await analyzeSocialUrl(urlInput) : await getSourceByUrl(urlInput, 5);
      
      if (res && res.error) {
        setError("Connection to source failed. Credibility cannot be determined.");
      } else {
        setResult(res);
      }
    } catch (err) {
      setError("An unexpected error occurred. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  const handleAnalyzeBulkText = async (text) => {
    if (!text) return;
    setResult(null);
    setError(null);
    setLoading(true);
    try {
      const res = await analyzeBulkSocialText(text);
      if (res && res.error) {
        setError("Failed to analyze text. Please try again.");
      } else {
        setResult(res);
      }
    } catch (err) {
      setError("Failed to analyze text. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (result && !loading && resultRef.current) {
      resultRef.current.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, [result, loading]);

  return (
    <div className="app-container">
      <style>{`
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { 
          font-family: 'Inter', sans-serif;
          background-color: #020617;
          color: #ffffff;
          overflow-x: hidden;
          width: 100vw;
        }
        .navbar {
          width: 100%;
          padding: 1.2rem 5%;
          display: flex;
          justify-content: space-between;
          align-items: center;
          backdrop-filter: blur(12px);
          background: rgba(2, 6, 23, 0.8);
          border-bottom: 1px solid rgba(255,255,255,0.1);
          position: sticky; top: 0; z-index: 1000;
        }
        .brand-logo { font-size: 1.8rem; font-weight: 800; color: #3b82f6; text-decoration: none; }
        .nav-links a { color: #94a3b8; text-decoration: none; margin-left: 2rem; font-weight: 500; }
        
        .hero { text-align: center; padding: 5rem 1.5rem 3rem; max-width: 900px; margin: 0 auto; }
        .hero h1 { font-size: clamp(2.5rem, 8vw, 3.5rem); font-weight: 800; margin-bottom: 1.5rem; }
        
        .search-area {
          max-width: 700px;
          margin: 2rem auto;
          background: rgba(255,255,255,0.03);
          padding: 2.5rem;
          border-radius: 24px;
          border: 1px solid rgba(255,255,255,0.1);
        }
        .custom-input {
          width: 100%; padding: 18px; border-radius: 12px; border: none;
          background: #ffffff; color: #000; font-size: 1.1rem; margin-bottom: 1rem;
        }
        .analyze-btn {
          width: 100%; padding: 18px; border-radius: 12px; border: none;
          background: linear-gradient(135deg, #3b82f6, #8b5cf6);
          color: white; font-weight: 700; font-size: 1.1rem; cursor: pointer;
        }

        /* Try Examples Styling */
        .examples-container { margin-top: 1.5rem; }
        .examples-label { font-size: 0.9rem; color: #94a3b8; margin-bottom: 10px; display: block; }
        .example-chips { display: flex; flex-wrap: wrap; gap: 10px; justify-content: center; }
        .chip {
          background: rgba(255,255,255,0.1);
          border: 1px solid rgba(255,255,255,0.1);
          color: white; padding: 6px 15px; border-radius: 20px;
          font-size: 0.85rem; cursor: pointer; transition: 0.3s;
        }
          /* App.js -ലെ സ്റ്റൈലിൽ ഇത് അപ്ഡേറ്റ് ചെയ്യുക */
.hero h1 { 
  font-size: clamp(2rem, 5vw, 2.8rem); /* വലിപ്പം അല്പം കുറച്ചു */
  font-weight: 800; 
  margin-bottom: 1rem;
  white-space: nowrap; /* സിംഗിൾ ലൈനിൽ വരാൻ */
}
        .chip:hover { background: rgba(59, 130, 246, 0.2); border-color: #3b82f6; }

        .features-grid {
          display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
          gap: 2rem; padding: 4rem 5%; max-width: 1200px; margin: 0 auto;
        }
        .feature-card {
          background: rgba(255,255,255,0.03); padding: 2rem; border-radius: 20px;
          border: 1px solid rgba(255,255,255,0.1);
        }
        @keyframes spin { to { transform: rotate(360deg); } }
      `}</style>

      <nav className="navbar">
        <a href="/" className="brand-logo">SourceTrust</a>
        <div className="nav-links">
          <a href="#home">Home</a>
          <a href="#features">Features</a>
        </div>
      </nav>

      <main id="home">
        <section className="hero">
          <h1>AI-Powered  <br/>Source Credibility Analysis</h1>
          <p style={{color: '#94a3b8', fontSize: '1.2rem'}}>Verify the authenticity of any information source instantly.</p>
          
          <div className="search-area">
            <input 
              className="custom-input"
              type="url"
              placeholder="Paste URL here..."
              value={urlInput}
              onChange={(e) => setUrlInput(e.target.value)}
            />
            <button className="analyze-btn" onClick={handleSourceByUrl} disabled={loading}>
              {loading ? "Analyzing..." : "Analyze Source"}
            </button>

            <div className="examples-container">
              <span className="examples-label">Try these examples:</span>
              <div className="example-chips">
                {sampleUrls.map((item) => (
                  <button 
                    key={item.label} 
                    className="chip"
                    onClick={() => setUrlInput(item.url)}
                  >
                    {item.label}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </section>

        {error && (
          <div style={{ maxWidth: '700px', margin: '1rem auto', padding: '1rem', background: 'rgba(239,68,68,0.1)', border: '1px solid #ef4444', borderRadius: '12px', color: '#fca5a5', textAlign: 'center' }}>
            {error}
          </div>
        )}

        {loading && (
          <div style={{textAlign: 'center', padding: '2rem'}}>
             <div style={{width: '40px', height: '40px', border: '4px solid #3b82f6', borderTopColor: 'transparent', borderRadius: '50%', animation: 'spin 1s linear infinite', margin: '0 auto'}}></div>
          </div>
        )}

        {result && (
          <div style={{ maxWidth: '1100px', margin: '2rem auto', padding: '0 20px' }} ref={resultRef}>
            <ResultCard result={result} onAnalyzeBulkText={handleAnalyzeBulkText} />
          </div>
        )}

        <section id="features" className="features-grid">
          <div className="feature-card">
            <h3>🛡️ Source Reliability</h3>
            <p style={{color: '#94a3b8', marginTop: '10px'}}>Analyze the reputation of news outlets based on historical patterns.</p>
          </div>
          <div className="feature-card">
            <h3>📊 Contextual Scoring</h3>
            <p style={{color: '#94a3b8', marginTop: '10px'}}>Detects linguistic signals like clickbait and emotional manipulation.</p>
          </div>
          <div className="feature-card">
            <h3>🔗 Cross-Platform Support</h3>
            <p style={{color: '#94a3b8', marginTop: '10px'}}>Handles both direct URLs and social media content seamlessly.</p>
          </div>
        </section>
      </main>

      <footer style={{padding: '3rem', textAlign: 'center', borderTop: '1px solid rgba(255,255,255,0.1)', opacity: 0.6}}>
        <p>© 2026 SourceTrust. Academic Project.</p>
      </footer>
    </div>
  );
}

export default App;