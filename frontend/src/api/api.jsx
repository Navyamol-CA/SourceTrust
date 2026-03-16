import axios from "axios";

const BASE_URL = "http://localhost:5000";

/* -----------------------------
   1. Single Content Prediction
----------------------------- */
export const predictContent = async (text) => {
  try {
    const res = await axios.post(`${BASE_URL}/predict`, { text });
    return res.data;
  } catch (err) {
    return { error: "Prediction failed" };
  }
};

/* -----------------------------
   2. Source Credibility Analysis (legacy)
----------------------------- */
export const getSourceByUrl = async (url, max_posts = 20) => {
  try {
    const res = await axios.post(`${BASE_URL}/analyze`, {
      url,
      max_posts,
    });
    return res.data;
  } catch (err) {
    return { error: err.response?.data?.error || "URL source check failed" };
  }
};

/* -----------------------------
   3. Social Media Scam & Credibility
----------------------------- */
export const analyzeSocialUrl = async (url) => {
  try {
    const res = await axios.post(`${BASE_URL}/api/analyze-social`, {
      url,
    });
    return res.data;
  } catch (err) {
    return { error: "Social media analysis failed" };
  }
};

export const analyzeBulkSocialText = async (text) => {
  try {
    const res = await axios.post(`${BASE_URL}/api/analyze-bulk-text`, {
      text,
    });
    return res.data;
  } catch (err) {
    return { error: "Bulk text analysis failed" };
  }
};

/* -----------------------------
   4. Compare Two Sources
----------------------------- */
export const compareSources = async (url1, url2) => {
  try {
    const res = await axios.post(`${BASE_URL}/compare`, {
      url1,
      url2,
    });
    return res.data;
  } catch (err) {
    return { error: err.response?.data?.error || "Comparison failed" };
  }
};
