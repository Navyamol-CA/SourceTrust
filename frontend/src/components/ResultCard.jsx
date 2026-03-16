import React from "react";

const ResultCard = ({ result, onAnalyzeBulkText, loading }) => {
  const [fallbackText, setFallbackText] = React.useState("");

  if (!result) return null;

  const getStatusInfo = (score) => {
    if (score >= 75) return { color: "#10b981", label: "Verified Source" };
    if (score >= 45) return { color: "#f59e0b", label: "Mixed Reliability" };
    return { color: "#ef4444", label: "Review Required" };
  };

  if (result.error) {
    return (
      <div style={{ padding: '2rem', background: 'rgba(239,68,68,0.1)', border: '1px solid #ef4444', borderRadius: '16px', color: '#fca5a5', textAlign: 'center' }}>
        ❌ {result.error}
      </div>
    );
  }

  /* -----------------------------
      SOCIAL MEDIA FALLBACK 
  ----------------------------- */
  if (result.analysis_type === "social" && result.status === "fallback_required") {
    return (
      <div className="glass-card">
        <style>{`
          .glass-card {
            background: rgba(255, 255, 255, 0.03);
            backdrop-filter: blur(15px);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 24px;
            padding: 2.5rem;
            margin-top: 2rem;
            box-shadow: 0 20px 50px rgba(0,0,0,0.3);
          }
          .custom-textarea {
            width: 100%; background: rgba(0,0,0,0.2); border: 1px solid rgba(255,255,255,0.1);
            color: white; border-radius: 12px; padding: 1rem; margin: 1rem 0; font-size: 1rem;
          }
          .action-btn {
            width: 100%; padding: 15px; border-radius: 12px; border: none;
            background: #3b82f6; color: white; font-weight: 700; cursor: pointer;
          }
        `}</style>
        <h3 style={{ color: '#f59e0b' }}>⚠️ Content Verification Required</h3>
        <p style={{ opacity: 0.8, marginTop: '10px' }}>സോഷ്യൽ മീഡിയ പോസ്റ്റ് നേരിട്ട് ലഭ്യമാക്കാൻ സാധിക്കുന്നില്ല. ദയവായി താഴെ ടെക്സ്റ്റ് പേസ്റ്റ് ചെയ്യുക.</p>
        <textarea
          className="custom-textarea"
          rows={5}
          value={fallbackText}
          onChange={(e) => setFallbackText(e.target.value)}
          placeholder="Paste the post content here..."
        />
        <button className="action-btn" onClick={() => onAnalyzeBulkText(fallbackText)} disabled={loading}>
          {loading ? "Analyzing..." : "Analyze Content"}
        </button>
      </div>
    );
  }

  /* -----------------------------
      MAIN RESULT DISPLAY
  ----------------------------- */
  const score = result.credibility_score || (result.prob_fake ? (1 - result.prob_fake) * 100 : 0);
  const status = getStatusInfo(score);

  return (
    <div className="result-container">
      <style>{`
        .result-container {
          background: rgba(255, 255, 255, 0.03);
          backdrop-filter: blur(15px);
          border: 1px solid rgba(255, 255, 255, 0.1);
          border-radius: 24px;
          padding: 2.5rem;
          margin-top: 2rem;
          max-width: 800px;
          margin-left: auto;
          margin-right: auto;
          animation: slideUp 0.5s ease-out;
        }
        .result-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 1.5rem;
        }
        .reliability-box {
          padding: 1rem 1.5rem;
          border-radius: 16px;
          border: 2px solid ${status.color};
          text-align: center;
        }
        .analysis-box {
          background: rgba(255, 255, 255, 0.05);
          padding: 1.8rem;
          border-radius: 16px;
          border-left: 5px solid ${status.color};
          margin-top: 1rem;
        }
        .summary-text {
          line-height: 1.7;
          font-size: 1.05rem;
          opacity: 0.95;
          color: #f8fafc;
        }
        @keyframes slideUp {
          from { opacity: 0; transform: translateY(20px); }
          to { opacity: 1; transform: translateY(0); }
        }
      `}</style>

      <div className="result-header">
        <div>
          <h2 style={{ fontSize: '1.8rem', marginBottom: '5px' }}>Verification Report</h2>
          <span style={{ color: status.color, fontWeight: '700', fontSize: '1.2rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span style={{ height: '10px', width: '10px', borderRadius: '50%', background: status.color }}></span>
            {result.trust_level || status.label}
          </span>
        </div>
        <div className="reliability-box">
          <div style={{ fontSize: '2rem', fontWeight: '800', color: status.color }}>{score.toFixed(0)}%</div>
          <div style={{ fontSize: '0.75rem', opacity: 0.7, textTransform: 'uppercase' }}>Reliability</div>
        </div>
      </div>

      {score >= 45 ? (
        result.friendly_summary && (
          <div className="analysis-box">
            <h4 style={{ color: status.color, marginBottom: '12px', fontSize: '1.1rem', fontWeight: '600' }}>
              🔍 AI Analysis Summary
            </h4>
            <p className="summary-text">{result.friendly_summary}</p>
          </div>
        )
      ) : (
        <div className="analysis-box" style={{ borderLeftColor: '#ef4444', background: 'rgba(239, 68, 68, 0.05)' }}>
          <h4 style={{ color: '#ef4444', marginBottom: '12px', fontSize: '1.1rem', fontWeight: '600' }}>
            ⚠️ Low Credibility Warning
          </h4>
          <p className="summary-text">
            Our AI model detected patterns associated with unverified or misleading content. 
            Cross-verification with official sources is highly recommended.
          </p>
        </div>
      )}

      {result.is_free_blog && (
        <div style={{ marginTop: '1.5rem', padding: '12px 20px', background: 'rgba(245,158,11,0.1)', borderRadius: '12px', border: '1px solid rgba(245,158,11,0.3)', fontSize: '0.9rem', color: '#fbbf24' }}>
          <strong>Note:</strong> High caution advised for self-published platforms.
        </div>
      )}
    </div>
  );
};

export default ResultCard;