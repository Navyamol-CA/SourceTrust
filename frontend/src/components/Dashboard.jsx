import React, { useState } from "react";

import {
  predictContent,
  getSourceByUrl,
  compareSources,
  socialScore,
} from "./api";

import ResultCard from "components/ResultCard";

const Dashboard = () => {
  const [text, setText] = useState("");
  const [url, setUrl] = useState("");
  const [url1, setUrl1] = useState("");
  const [url2, setUrl2] = useState("");
  const [socialPosts, setSocialPosts] = useState("");

  const [result, setResult] = useState(null);

  /* -----------------------------
     Handlers
  ----------------------------- */

  const handlePredict = async () => {
    const res = await predictContent(text);
    setResult(res);
  };

  const handleUrlCheck = async () => {
    const res = await getSourceByUrl(url, 20);
    setResult(res);
  };

  const handleCompare = async () => {
    const res = await compareSources(url1, url2);
    setResult(res);
  };

  const handleSocialCheck = async () => {
    const postsArray = socialPosts.split("\n").filter((p) => p.trim() !== "");
    const res = await socialScore(postsArray);
    setResult(res);
  };

  return (
    <div style={{ padding: "20px" }}>
      <h1>SourceTrust Dashboard</h1>

      {/* ---------------- SINGLE TEXT ---------------- */}
      <h2>1. Check Single News/Text</h2>
      <textarea
        rows="3"
        value={text}
        onChange={(e) => setText(e.target.value)}
        placeholder="Enter news headline or claim..."
        style={{ width: "100%" }}
      />
      <button onClick={handlePredict}>Predict</button>

      <hr />

      {/* ---------------- SOURCE URL ---------------- */}
      <h2>2. Check Source Credibility (URL)</h2>
      <input
        value={url}
        onChange={(e) => setUrl(e.target.value)}
        placeholder="Enter website/news page URL"
        style={{ width: "100%" }}
      />
      <button onClick={handleUrlCheck}>Check Source</button>

      <hr />

      {/* ---------------- SOCIAL MEDIA ---------------- */}
      <h2>3. Social Media Credibility (Paste Posts)</h2>
      <textarea
        rows="5"
        value={socialPosts}
        onChange={(e) => setSocialPosts(e.target.value)}
        placeholder="Paste posts (one per line)..."
        style={{ width: "100%" }}
      />
      <button onClick={handleSocialCheck}>Check Social Page</button>

      <hr />

      {/* ---------------- COMPARE ---------------- */}
      <h2>4. Compare Two Sources</h2>

      <input
        value={url1}
        onChange={(e) => setUrl1(e.target.value)}
        placeholder="Enter Source URL 1"
        style={{ width: "100%" }}
      />

      <input
        value={url2}
        onChange={(e) => setUrl2(e.target.value)}
        placeholder="Enter Source URL 2"
        style={{ width: "100%", marginTop: "10px" }}
      />

      <button onClick={handleCompare}>Compare Sources</button>

      {/* ---------------- RESULT ---------------- */}
      <ResultCard result={result} />
    </div>
  );
};

export default Dashboard;
