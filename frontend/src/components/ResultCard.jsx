import React from "react";

const ResultCard = ({ result }) => {
  if (!result) return null;

  if (result.error) {
    return (
      <div className="alert alert-danger" role="alert">
        ❌ {result.error}
      </div>
    );
  }

  /* -----------------------------
     SINGLE CONTENT RESULT
  ----------------------------- */
  if (result.label !== undefined) {
    return (
      <div className="card mt-4">
        <div className="card-header bg-primary text-white">
          <h4 className="mb-0">Single Content Prediction</h4>
        </div>
        <div className="card-body">
          <div className="row">
            <div className="col-md-6">
              <p className="h5">
                Result:{" "}
                <span className={`badge ${result.label === 0 ? "bg-danger" : "bg-success"}`}>
                  {result.label === 0 ? "Fake" : "Real"}
                </span>
              </p>
            </div>
            <div className="col-md-6">
              <p className="h5">
                Confidence: {(result.confidence * 100).toFixed(2)}%
              </p>
            </div>
          </div>
        </div>
      </div>
    );
  }

  /* -----------------------------
     SOURCE CREDIBILITY RESULT
  ----------------------------- */
  if (result.credibility_score !== undefined) {
    const score = result.credibility_score;

    // Prefer backend-provided trust level, otherwise derive from score
    let trustLevel = result.trust_level;
    if (!trustLevel) {
      if (score >= 75) trustLevel = "High";
      else if (score >= 50) trustLevel = "Medium";
      else trustLevel = "Low";
    }

    // Determine progress bar color based on trust level
    let progressColor = "bg-danger";
    if (trustLevel === "High") progressColor = "bg-success";
    else if (trustLevel === "Medium") progressColor = "bg-warning";

     // Badge-style inline styles so it looks like a tag even without Bootstrap
    const baseBadgeStyle = {
      display: "inline-block",
      padding: "0.3rem 0.9rem",
      borderRadius: "999px",
      fontWeight: 600,
      fontSize: "0.9rem",
      minWidth: "90px",
      textAlign: "center",
    };

    let trustBadgeStyle = { ...baseBadgeStyle, backgroundColor: "#dc3545", color: "#fff" }; // Low = red
    if (trustLevel === "High") {
      trustBadgeStyle = { ...baseBadgeStyle, backgroundColor: "#198754", color: "#fff" }; // Green
    } else if (trustLevel === "Medium") {
      trustBadgeStyle = { ...baseBadgeStyle, backgroundColor: "#fd7e14", color: "#212529" }; // Orange
    }

    return (
      <div className="card mt-4">
        <div className="card-header bg-info text-white">
          <h4 className="mb-0">Source Credibility Report</h4>
        </div>
        <div className="card-body pt-4">
          {/* Credibility Score */}
          <div className="row mb-4">
            <div className="col-md-8">
              <h5>Credibility Score</h5>
              <div className="progress" style={{ height: "25px" }}>
                <div 
                  className={`progress-bar ${progressColor}`}
                  role="progressbar"
                  style={{ width: `${score}%` }}
                  aria-valuenow={score}
                  aria-valuemin="0"
                  aria-valuemax="100"
                >
                  {score.toFixed(1)}%
                </div>
              </div>
            </div>
            <div className="col-md-4 d-flex flex-column align-items-md-end align-items-start justify-content-center mt-3 mt-md-0">
              <h6 className="text-muted mb-2">Trust Level</h6>
              <span style={trustBadgeStyle}>{trustLevel}</span>
            </div>
          </div>

          {/* AI Verification Summary */}
          {result.friendly_summary && (
            <div className="mb-4">
              <h5>AI Verification Analysis</h5>
              <p className="mb-0">{result.friendly_summary}</p>
            </div>
          )}

          {/* Detailed Analysis */}
          {result.detailed_analysis && (
            <div className="row mb-4">
              <div className="col-12">
                <h6>Detailed Analysis</h6>
                <div className="row">
                  <div className="col-md-6">
                    <small className="text-muted">
                      Total Contents Analyzed: <strong>{result.detailed_analysis.total_contents}</strong>
                    </small>
                  </div>
                  <div className="col-md-6">
                    <small className="text-muted">
                      Real Content: <strong>{result.detailed_analysis.num_real}</strong>
                    </small>
                  </div>
                  <div className="col-md-6">
                    <small className="text-muted">
                      Fake Content: <strong>{result.detailed_analysis.num_fake}</strong>
                    </small>
                  </div>
                  <div className="col-md-6">
                    <small className="text-muted">
                      Average Confidence: <strong>{(result.detailed_analysis.avg_confidence * 100).toFixed(1)}%</strong>
                    </small>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* AI Word Analysis (LIME-based) */}
          {result.word_analysis && ( 
            (result.word_analysis.positive && result.word_analysis.positive.length > 0) ||
            (result.word_analysis.negative && result.word_analysis.negative.length > 0)
          ) && (
            <div className="row mt-3">
              <div className="col-12">
                <h6>Key Supporting Words</h6>

                {/* Positive (Real-supporting) words */}
                {result.word_analysis.positive && result.word_analysis.positive.length > 0 && (
                  <div className="mb-2">
                    <small className="text-muted d-block mb-1">
                      Words supporting credibility (Real)
                    </small>
                    {result.word_analysis.positive.map((word, idx) => (
                      <span
                        key={`pos-${idx}`}
                        className="badge bg-success me-1 mb-1"
                      >
                        {word}
                      </span>
                    ))}
                  </div>
                )}

                {/* Negative (Fake-suggesting) words */}
                {result.word_analysis.negative && result.word_analysis.negative.length > 0 && (
                  <div>
                    <small className="text-muted d-block mb-1">
                      Words suggesting unreliability (Fake)
                    </small>
                    {result.word_analysis.negative.map((word, idx) => (
                      <span
                        key={`neg-${idx}`}
                        className="badge bg-danger me-1 mb-1"
                      >
                        {word}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Fetched Posts Info */}
          {result.fetched_posts && (
            <div className="mt-3">
              <small className="text-muted">
                Posts successfully analyzed: {result.fetched_posts}
              </small>
            </div>
          )}
        </div>
      </div>
    );
  }

  return null;
};

export default ResultCard;
