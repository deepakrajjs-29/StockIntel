/**
 * app.js — Main application logic for StockIntel
 */

(() => {
  "use strict";

  // ── State ────────────────────────────────────────────────
  let currentSymbol = "";
  let currentProfile = {};
  let currentQuote = {};
  let currentFundamentals = {};
  let currentAnalysis = {};
  let currentNews = [];
  let currentAINews = {};
  let searchTimeout = null;

  // ── DOM References ───────────────────────────────────────
  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => document.querySelectorAll(sel);

  const heroSection = $("#heroSection");
  const dashboard = $("#dashboard");
  const searchInput = $("#searchInput");
  const searchSuggestions = $("#searchSuggestions");
  const searchInputDash = $("#searchInputDash");
  const searchSuggestionsDash = $("#searchSuggestionsDash");
  const pageLoader = $("#pageLoader");
  const settingsModal = $("#settingsModal");
  const geminiKeyInput = $("#geminiKeyInput");
  const btnExport = $("#btnExport");

  // ── Page Load ────────────────────────────────────────────
  window.addEventListener("load", () => {
    setTimeout(() => pageLoader.classList.add("hidden"), 600);
  });

  // ── Toast ────────────────────────────────────────────────
  function showToast(message, type = "info") {
    const container = $("#toastContainer");
    const toast = document.createElement("div");
    toast.className = `toast ${type}`;
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => toast.remove(), 4000);
  }

  // ── Search Logic ─────────────────────────────────────────
  function setupSearch(input, suggestionsEl) {
    input.addEventListener("input", () => {
      clearTimeout(searchTimeout);
      const q = input.value.trim();
      if (q.length < 1) { suggestionsEl.classList.remove("active"); return; }
      searchTimeout = setTimeout(async () => {
        try {
          const results = await StockAPI.search(q);
          renderSuggestions(results, suggestionsEl, input);
        } catch (e) {
          console.error("Search error:", e);
        }
      }, 300);
    });

    input.addEventListener("keydown", (e) => {
      if (e.key === "Enter") {
        const q = input.value.trim().toUpperCase();
        if (q) {
          suggestionsEl.classList.remove("active");
          loadStock(q);
        }
      }
    });

    document.addEventListener("click", (e) => {
      if (!input.contains(e.target) && !suggestionsEl.contains(e.target)) {
        suggestionsEl.classList.remove("active");
      }
    });
  }

  function renderSuggestions(results, suggestionsEl, input) {
    suggestionsEl.innerHTML = "";
    if (results.length === 0) {
      suggestionsEl.classList.remove("active");
      return;
    }
    results.forEach((item) => {
      const div = document.createElement("div");
      div.className = "suggestion-item";
      div.innerHTML = `
        <span class="suggestion-symbol">${item.symbol}</span>
        <span class="suggestion-name">${item.description || ""}</span>
      `;
      div.addEventListener("click", () => {
        input.value = item.symbol;
        suggestionsEl.classList.remove("active");
        loadStock(item.symbol);
      });
      suggestionsEl.appendChild(div);
    });
    suggestionsEl.classList.add("active");
  }

  setupSearch(searchInput, searchSuggestions);
  setupSearch(searchInputDash, searchSuggestionsDash);

  // ── Load Stock ───────────────────────────────────────────
  async function loadStock(symbol) {
    currentSymbol = symbol.toUpperCase();
    showToast(`Loading data for ${currentSymbol}...`, "info");

    heroSection.style.display = "none";
    dashboard.classList.add("active");
    btnExport.style.display = "inline-flex";

    // Show chart loading
    $("#chartLoading").classList.add("active");

    try {
      // Parallel data fetch
      const [quote, profile, fundamentals, candles, analysis, news] = await Promise.all([
        StockAPI.getQuote(currentSymbol),
        StockAPI.getProfile(currentSymbol),
        StockAPI.getFundamentals(currentSymbol),
        StockAPI.getCandles(currentSymbol, "1M"),
        StockAPI.getAnalysis(currentSymbol),
        StockAPI.getNews(currentSymbol),
      ]);

      currentQuote = quote;
      currentProfile = profile;
      currentFundamentals = fundamentals;
      currentAnalysis = analysis;
      currentNews = news;

      renderDashboard();
      showToast(`${currentSymbol} data loaded successfully`, "success");

      // AI news in background if key available
      if (StockAPI.hasGeminiKey()) {
        loadAINews();
      }
    } catch (e) {
      console.error("Load error:", e);
      showToast("Failed to load stock data. Check your Finnhub API key.", "error");
    }

    $("#chartLoading").classList.remove("active");
  }

  // ── Render Dashboard ─────────────────────────────────────
  function renderDashboard() {
    // Header
    const logo = $("#companyLogo");
    if (currentProfile.logo) {
      logo.src = currentProfile.logo;
      logo.style.display = "block";
    } else {
      logo.style.display = "none";
    }

    $("#companyName").textContent = currentProfile.name || currentSymbol;
    $("#companyTicker").textContent = `${currentSymbol} · ${currentProfile.exchange || ""} · ${currentProfile.industry || ""}`;

    // Price
    const price = currentQuote.current_price;
    const change = currentQuote.change;
    const changePct = currentQuote.change_percent;
    $("#priceValue").textContent = price != null ? `$${price.toFixed(2)}` : "—";

    const priceChangeEl = $("#priceChange");
    if (change != null) {
      const isPositive = change >= 0;
      priceChangeEl.textContent = `${isPositive ? "+" : ""}${change.toFixed(2)} (${isPositive ? "+" : ""}${changePct.toFixed(2)}%)`;
      priceChangeEl.className = `price-change ${isPositive ? "positive" : "negative"}`;
    }

    // Chart
    renderChart("1M");

    // Fundamentals
    renderFundamentals();

    // Technical Analysis
    renderAnalysis();

    // News
    renderNews();

    // Reset AI sections
    if (!StockAPI.hasGeminiKey()) {
      $("#aiNewsContent").innerHTML = `<p style="color:var(--text-muted);">Enter your Gemini API key to enable AI analysis.</p>`;
    }
    $("#aiSummaryContent").innerHTML = `<p style="color:var(--text-muted);">Click the button above to generate a comprehensive AI investment summary.</p>`;
  }

  // ── Chart ────────────────────────────────────────────────
  async function renderChart(range) {
    $("#chartLoading").classList.add("active");
    try {
      const candles = await StockAPI.getCandles(currentSymbol, range);
      ChartModule.init("priceChart", candles);
    } catch (e) {
      console.error("Chart error:", e);
    }
    $("#chartLoading").classList.remove("active");
  }

  // Chart filter buttons
  $$("#chartFilters .chart-filter-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      $$("#chartFilters .chart-filter-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      renderChart(btn.dataset.range);
    });
  });

  // ── Fundamentals Grid ────────────────────────────────────
  function renderFundamentals() {
    const grid = $("#fundamentalsGrid");
    const f = currentFundamentals;
    const metrics = [
      { label: "PE Ratio", value: fmtNum(f.pe_ratio) },
      { label: "EPS", value: fmtNum(f.eps) },
      { label: "P/B Ratio", value: fmtNum(f.pb_ratio) },
      { label: "ROE", value: fmtNum(f.roe, "%") },
      { label: "ROA", value: fmtNum(f.roa, "%") },
      { label: "D/E Ratio", value: fmtNum(f.debt_to_equity) },
      { label: "Rev Growth", value: fmtNum(f.revenue_growth, "%") },
      { label: "Profit Margin", value: fmtNum(f.profit_margin, "%") },
      { label: "Div Yield", value: fmtNum(f.dividend_yield, "%") },
      { label: "Beta", value: fmtNum(f.beta) },
      { label: "52W High", value: fmtNum(f["52_week_high"], "", "$") },
      { label: "52W Low", value: fmtNum(f["52_week_low"], "", "$") },
    ];

    grid.innerHTML = metrics.map((m) => `
      <div class="metric-item">
        <div class="metric-label">${m.label}</div>
        <div class="metric-value">${m.value}</div>
      </div>
    `).join("");
  }

  // ── Analysis ─────────────────────────────────────────────
  function renderAnalysis() {
    const a = currentAnalysis;

    // Analysis Grid
    const items = [
      { label: "Trend", value: a.trend, colorClass: trendColor(a.trend) },
      { label: "Market Position", value: a.market_position, colorClass: "neutral" },
      { label: "Buy Opportunity", value: a.buy_opportunity, colorClass: buyColor(a.buy_opportunity) },
      { label: "Future Outlook", value: a.future_outlook, colorClass: outlookColor(a.future_outlook) },
    ];

    $("#analysisGrid").innerHTML = items.map((i) => `
      <div class="analysis-item">
        <div class="analysis-label">${i.label}</div>
        <div class="analysis-value ${i.colorClass}">${i.value || "N/A"}</div>
      </div>
    `).join("");

    // Indicators
    const ind = a.indicators || {};
    const pills = [
      { label: "RSI (14)", value: fmtNum(ind.rsi) },
      { label: "SMA 20", value: fmtNum(ind.sma_20, "", "$") },
      { label: "SMA 50", value: fmtNum(ind.sma_50, "", "$") },
      { label: "MACD", value: fmtNum(ind.macd) },
      { label: "Signal", value: fmtNum(ind.macd_signal) },
      { label: "Histogram", value: fmtNum(ind.macd_histogram) },
    ];
    $("#indicatorPills").innerHTML = pills.map((p) => `
      <div class="indicator-pill">
        <div class="ind-label">${p.label}</div>
        <div class="ind-value">${p.value}</div>
      </div>
    `).join("");

    // Score
    const score = a.stock_score || 0;
    const circumference = 2 * Math.PI * 65; // 408
    const offset = circumference - (score / 100) * circumference;
    const circle = $("#scoreCircle");
    circle.style.strokeDasharray = `${circumference}`;
    setTimeout(() => { circle.style.strokeDashoffset = `${offset}`; }, 100);

    // Score color
    if (score >= 60) {
      circle.style.stroke = "#10b981";
    } else if (score >= 40) {
      circle.style.stroke = "#f59e0b";
    } else {
      circle.style.stroke = "#ef4444";
    }

    $("#scoreNumber").textContent = score;
    $("#scoreLabelText").textContent = a.score_label || "—";

    // Risks
    const riskList = $("#riskList");
    riskList.innerHTML = (a.risks || []).map((r) => {
      const safe = r.includes("No major risks");
      return `<li class="risk-item ${safe ? "safe" : ""}">${r}</li>`;
    }).join("");

    // Patterns
    const patternList = $("#patternList");
    patternList.innerHTML = (a.patterns || []).map((p) => `
      <div class="pattern-item">
        <div class="pattern-name">${p.pattern}</div>
        <div class="pattern-impl">${p.implication}</div>
      </div>
    `).join("");
  }

  // ── News ─────────────────────────────────────────────────
  function renderNews() {
    const list = $("#newsList");
    if (!currentNews.length) {
      list.innerHTML = '<p style="color:var(--text-muted);font-size:13px;">No recent news found.</p>';
      return;
    }
    list.innerHTML = currentNews.map((n) => {
      const d = new Date(n.datetime * 1000).toLocaleDateString();
      return `
        <div class="news-item">
          <div class="news-headline"><a href="${n.url}" target="_blank" rel="noopener">${n.headline}</a></div>
          <div class="news-source">${n.source} · ${d}</div>
        </div>
      `;
    }).join("");
  }

  // ── AI News ──────────────────────────────────────────────
  async function loadAINews() {
    $("#aiNewsLoading").classList.add("active");
    try {
      const result = await StockAPI.getAINews(currentSymbol);
      currentAINews = result;
      renderAINews(result);
    } catch (e) {
      if (e.message === "NO_KEY") {
        $("#aiNewsContent").innerHTML = `<p style="color:var(--text-muted);">Enter your Gemini API key to enable AI analysis.</p>`;
      } else {
        $("#aiNewsContent").innerHTML = `<p style="color:var(--accent-red);">AI analysis unavailable. Please check your Gemini API key.</p>`;
      }
    }
    $("#aiNewsLoading").classList.remove("active");
  }

  function renderAINews(data) {
    const el = $("#aiNewsContent");
    const sentimentClass = data.news_sentiment || "Unknown";
    const highlights = (data.key_highlights || []).map((h) => `<li>${h}</li>`).join("");
    el.innerHTML = `
      <p><strong>Company Status:</strong> ${data.company_status || "N/A"}</p>
      <p><strong>News Sentiment:</strong> <span class="sentiment-badge ${sentimentClass}">${sentimentClass}</span></p>
      <p><strong>Market Outlook:</strong> ${data.market_outlook || "N/A"}</p>
      ${highlights ? `<p><strong>Key Highlights:</strong></p><ul style="padding-left:20px;color:var(--text-secondary);font-size:13px;">${highlights}</ul>` : ""}
      <div class="based-on-label">Based on AI</div>
    `;
  }

  // ── Chatbot ──────────────────────────────────────────────
  const chatMessages = $("#chatMessages");
  const chatInput = $("#chatInput");
  const chatSendBtn = $("#chatSendBtn");

  function addChatMessage(text, sender) {
    const div = document.createElement("div");
    div.className = `chat-msg ${sender}`;
    div.innerHTML = text;
    if (sender === "ai") {
      div.innerHTML += `<div class="label">Based on AI</div>`;
    }
    chatMessages.appendChild(div);
    chatMessages.scrollTop = chatMessages.scrollHeight;
  }

  async function sendChat() {
    const msg = chatInput.value.trim();
    if (!msg) return;
    chatInput.value = "";

    addChatMessage(msg, "user");

    if (!StockAPI.hasGeminiKey()) {
      addChatMessage("Please set your Gemini API key in settings to use the AI assistant.", "ai");
      return;
    }

    // Build context
    const context = `
Company: ${currentProfile.name || currentSymbol} (${currentSymbol})
Current Price: $${currentQuote.current_price || "N/A"}
Change: ${currentQuote.change || "N/A"} (${currentQuote.change_percent || "N/A"}%)
PE Ratio: ${currentFundamentals.pe_ratio || "N/A"}
EPS: ${currentFundamentals.eps || "N/A"}
ROE: ${currentFundamentals.roe || "N/A"}%
Revenue Growth: ${currentFundamentals.revenue_growth || "N/A"}%
Trend: ${currentAnalysis.trend || "N/A"}
Market Position: ${currentAnalysis.market_position || "N/A"}
Buy Opportunity: ${currentAnalysis.buy_opportunity || "N/A"}
Stock Score: ${currentAnalysis.stock_score || "N/A"}/100 (${currentAnalysis.score_label || ""})
Risks: ${(currentAnalysis.risks || []).join(", ")}
News Sentiment: ${currentAINews.news_sentiment || "N/A"}
Market Outlook: ${currentAINews.market_outlook || "N/A"}
    `.trim();

    addChatMessage(`<div class="spinner" style="width:20px;height:20px;"></div> Thinking...`, "ai");

    try {
      const result = await StockAPI.chat(msg, context);
      // Remove thinking message
      chatMessages.lastElementChild.remove();
      addChatMessage(result.reply || result, "ai");
    } catch (e) {
      chatMessages.lastElementChild.remove();
      addChatMessage("Sorry, I couldn't process your request. Please check your API key.", "ai");
    }
  }

  chatSendBtn.addEventListener("click", sendChat);
  chatInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter") sendChat();
  });

  // ── AI Summary ───────────────────────────────────────────
  $("#btnGenSummary").addEventListener("click", async () => {
    if (!StockAPI.hasGeminiKey()) {
      showToast("Set your Gemini API key first.", "error");
      settingsModal.classList.add("active");
      return;
    }
    if (!currentSymbol) {
      showToast("Search for a stock first.", "error");
      return;
    }
    $("#aiSummaryLoading").classList.add("active");
    try {
      const result = await StockAPI.getAISummary(currentSymbol);
      $("#aiSummaryContent").innerHTML = `
        <div style="white-space:pre-wrap;font-size:14px;color:var(--text-secondary);line-height:1.8;">${result.summary}</div>
        <div class="based-on-label">Based on AI</div>
      `;
      showToast("AI Investment Summary generated!", "success");
    } catch (e) {
      $("#aiSummaryContent").innerHTML = `<p style="color:var(--accent-red);">Failed to generate summary. Check your API key.</p>`;
      showToast("Summary generation failed.", "error");
    }
    $("#aiSummaryLoading").classList.remove("active");
  });

  // ── PDF Export ───────────────────────────────────────────
  btnExport.addEventListener("click", async () => {
    if (!currentSymbol) return;
    showToast("Generating PDF report...", "info");
    try {
      await StockAPI.exportPDF(currentSymbol);
      showToast("PDF report downloaded!", "success");
    } catch (e) {
      showToast("Failed to export PDF.", "error");
    }
  });

  // ── Settings Modal ───────────────────────────────────────
  $("#btnSettings").addEventListener("click", () => {
    geminiKeyInput.value = StockAPI.getGeminiKey();
    settingsModal.classList.add("active");
  });

  $("#btnCloseModal").addEventListener("click", () => {
    settingsModal.classList.remove("active");
  });

  settingsModal.addEventListener("click", (e) => {
    if (e.target === settingsModal) settingsModal.classList.remove("active");
  });

  $("#btnSaveKey").addEventListener("click", () => {
    const key = geminiKeyInput.value.trim();
    if (key) {
      StockAPI.setGeminiKey(key);
      showToast("Gemini API key saved!", "success");
      settingsModal.classList.remove("active");
      // Reload AI features if stock is loaded
      if (currentSymbol) loadAINews();
    } else {
      showToast("Please enter a valid API key.", "error");
    }
  });

  $("#btnClearKey").addEventListener("click", () => {
    StockAPI.clearGeminiKey();
    geminiKeyInput.value = "";
    showToast("API key cleared.", "info");
  });

  // ── Utility ──────────────────────────────────────────────
  function fmtNum(val, suffix = "", prefix = "") {
    if (val == null || val === undefined) return "N/A";
    if (typeof val === "number") return `${prefix}${val.toFixed(2)}${suffix}`;
    return `${prefix}${val}${suffix}`;
  }

  function trendColor(t) {
    if (t === "Bullish") return "bullish";
    if (t === "Bearish") return "bearish";
    return "neutral";
  }

  function buyColor(b) {
    if (b === "Undervalued") return "bullish";
    if (b === "Overvalued") return "bearish";
    return "neutral";
  }

  function outlookColor(o) {
    if (o === "Possible Uptrend") return "bullish";
    if (o === "Possible Downtrend") return "bearish";
    return "neutral";
  }

})();
