import React from "react";

const ResultCard = ({ result }) => {
  if (!result) return null;

  if (result.error) {
    return (
      <div style={{ padding: "10px", color: "red" }}>
        ❌ {result.error}
      </div>
    );
  }

  /* -----------------------------
     SINGLE CONTENT RESULT
  ----------------------------- */
  if (result.label !== undefined) {
    return (
      <div style={boxStyle}>
        <h2>Single Content Prediction</h2>

        <p>
          Result:{" "}
          <b style={{ color: result.label === 0 ? "red" : "green" }}>
            {result.label === 0 ? "Fake" : "Real"}
          </b>
        </p>

        <p>Confidence: {(result.confidence * 100).toFixed(2)}%</p>
      </div>
    );
  }

  /* -----------------------------
     SOURCE RESULT
  ----------------------------- */
  if (result.trust_score !== undefined) {
    return (
      <div style={boxStyle}>
        <h2>Source Credibility Report</h2>

        <p>
          Trust Score: <b>{result.trust_score}%</b>
        </p>

        <p>Total Posts Checked: {result.total_posts}</p>
        <p>Fake Posts Found: {result.fake_posts}</p>

        <hr />

        <h3>Latest Posts Analysis</h3>

        <ul>
          {result.posts.map((post, index) => (
            <li key={index} style={{ marginBottom: "8px" }}>
              {post.text} →{" "}
              <b style={{ color: post.label === 0 ? "red" : "green" }}>
                {post.label === 0 ? "Fake" : "Real"}
              </b>{" "}
              ({(post.confidence * 100).toFixed(1)}%)
            </li>
          ))}
        </ul>
      </div>
    );
  }

  return null;
};

const boxStyle = {
  border: "1px solid #ccc",
  padding: "15px",
  marginTop: "15px",
  borderRadius: "10px",
};

export default ResultCard;
