import React, { useState } from "react";
import { getSourceByUrl } from "./api/api";
import ResultCard from "./components/ResultCard";

function App() {
  const [urlInput, setUrlInput] = useState("");
  const [result, setResult] = useState(null);

  const handleSourceByUrl = async () => {
    if (!urlInput) return;
    const res = await getSourceByUrl(urlInput, 5);
    setResult(res);
  }

  return (
    <div style={{padding:"20px"}}>
      <h1>SourceTrust</h1>

      <div style={{marginBottom:"20px"}}>
        <h3>Source URL</h3>
        <input
          type="text"
          value={urlInput}
          onChange={(e) => setUrlInput(e.target.value)}
          placeholder="https://example.com"
          size={50}
        />
        <br />
        <button onClick={handleSourceByUrl}>Analyze Source</button>
      </div>

      <ResultCard result={result} />
    </div>
  );
}

export default App;
