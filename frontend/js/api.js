/**
 * api.js — API communication layer & Gemini key management
 */

const API_BASE = "";

const StockAPI = {
  // ── Gemini Key Management ────────────────────────────────
  getGeminiKey() {
    return localStorage.getItem("gemini_api_key") || "";
  },

  setGeminiKey(key) {
    localStorage.setItem("gemini_api_key", key);
  },

  clearGeminiKey() {
    localStorage.removeItem("gemini_api_key");
  },

  hasGeminiKey() {
    return !!this.getGeminiKey();
  },

  // ── Stock Data Endpoints ─────────────────────────────────
  async search(query) {
    const res = await fetch(`${API_BASE}/api/search?q=${encodeURIComponent(query)}`);
    if (!res.ok) throw new Error("Search failed");
    return res.json();
  },

  async getQuote(symbol) {
    const res = await fetch(`${API_BASE}/api/quote?symbol=${encodeURIComponent(symbol)}`);
    if (!res.ok) throw new Error("Quote failed");
    return res.json();
  },

  async getProfile(symbol) {
    const res = await fetch(`${API_BASE}/api/profile?symbol=${encodeURIComponent(symbol)}`);
    if (!res.ok) throw new Error("Profile failed");
    return res.json();
  },

  async getFundamentals(symbol) {
    const res = await fetch(`${API_BASE}/api/fundamentals?symbol=${encodeURIComponent(symbol)}`);
    if (!res.ok) throw new Error("Fundamentals failed");
    return res.json();
  },

  async getCandles(symbol, range = "1M") {
    const res = await fetch(`${API_BASE}/api/candles?symbol=${encodeURIComponent(symbol)}&range=${range}`);
    if (!res.ok) throw new Error("Candles failed");
    return res.json();
  },

  async getNews(symbol) {
    const res = await fetch(`${API_BASE}/api/news?symbol=${encodeURIComponent(symbol)}`);
    if (!res.ok) throw new Error("News failed");
    return res.json();
  },

  async getAnalysis(symbol) {
    const res = await fetch(`${API_BASE}/api/analysis?symbol=${encodeURIComponent(symbol)}`);
    if (!res.ok) throw new Error("Analysis failed");
    return res.json();
  },


  // ── AI Endpoints (require Gemini key) ────────────────────
  async getAINews(symbol) {
    const key = this.getGeminiKey();
    if (!key) throw new Error("NO_KEY");
    const res = await fetch(`${API_BASE}/api/ai/news`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ api_key: key, symbol }),
    });
    if (!res.ok) throw new Error("AI News failed");
    return res.json();
  },

  async chat(message, context) {
    const key = this.getGeminiKey();
    if (!key) throw new Error("NO_KEY");
    const res = await fetch(`${API_BASE}/api/ai/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ api_key: key, message, context }),
    });
    if (!res.ok) throw new Error("Chat failed");
    return res.json();
  },

  async getAISummary(symbol) {
    const key = this.getGeminiKey();
    if (!key) throw new Error("NO_KEY");
    const res = await fetch(`${API_BASE}/api/ai/summary`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ api_key: key, symbol }),
    });
    if (!res.ok) throw new Error("AI Summary failed");
    return res.json();
  },

  async exportPDF(symbol) {
    const key = this.getGeminiKey();
    const res = await fetch(`${API_BASE}/api/export/pdf`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ api_key: key || null, symbol }),
    });
    if (!res.ok) throw new Error("PDF export failed");
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `${symbol}_report.pdf`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  },
};
