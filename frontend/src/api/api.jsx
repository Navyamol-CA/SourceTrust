import axios from "axios";

const BASE_URL = "http://127.0.0.1:5000";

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
   2. Source Score from Contents
----------------------------- */
export const getSourceScore = async (contents) => {
  try {
    const res = await axios.post(`${BASE_URL}/source_score`, { contents });
    return res.data;
  } catch (err) {
    return { error: "Source scoring failed" };
  }
};

/* -----------------------------
   3. Source Credibility by URL
----------------------------- */
export const getSourceByUrl = async (url, max_posts = 20) => {
  try {
    const res = await axios.post(`${BASE_URL}/source_url`, {
      url,
      max_posts,
    });
    return res.data;
  } catch (err) {
    return { error: "URL source check failed" };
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
    return { error: "Comparison failed" };
  }
};

/* -----------------------------
   5. Social Media Credibility
----------------------------- */
export const socialScore = async (posts) => {
  try {
    const res = await axios.post(`${BASE_URL}/social_score`, {
      posts,
    });
    return res.data;
  } catch (err) {
    return { error: "Social scoring failed" };
  }
};
