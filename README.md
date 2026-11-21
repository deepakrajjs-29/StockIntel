<div align="center">

# 📈 StockIntel v2.0
### *Next-Gen AI-Powered Stock Intelligence & Real-Time Financial Analytics*

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI_v0.115-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Google Gemini](https://img.shields.io/badge/AI_Engine-Gemini_2.0_Flash-4285F4?style=for-the-badge&logo=googlegemini&logoColor=white)](https://ai.google.dev)
[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org)
[![Chart.js](https://img.shields.io/badge/Visuals-Chart.js_v4.4-FF6384?style=for-the-badge&logo=chartdotjs&logoColor=white)](https://www.chartjs.org)
[![ReportLab](https://img.shields.io/badge/PDF_Engine-ReportLab_v4.2-FF9900?style=for-the-badge&logo=adobeacrobatreader&logoColor=white)](https://www.reportlab.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-00f5a0?style=for-the-badge)](LICENSE)

<br/>

```
  ███████╗████████╗ ██████╗  ██████╗██╗  ██╗██╗███╗   ██╗████████╗███████╗██╗     
  ██╔════╝╚══██╔══╝██╔═══██╗██╔════╝██║ ██╔╝██║████╗  ██║╚══██╔══╝██╔════╝██║     
  ███████╗   ██║   ██║   ██║██║     █████╔╝ ██║██╔██╗ ██║   ██║   █████╗  ██║     
  ╚════██║   ██║   ██║   ██║██║     ██╔═██╗ ██║██║╚██╗██║   ██║   ██╔══╝  ██║     
  ███████║   ██║   ╚██████╔╝╚██████╗██║  ██╗██║██║ ╚████║   ██║   ███████╗███████╗
  ╚══════╝   ╚═╝    ╚═════╝  ╚═════╝╚═╝  ╚═╝╚═╝╚═╝  ╚═══╝   ╚═╝   ╚══════╝╚══════╝
```

<p align="center">
  <b>Transforming raw market volatility into actionable, institutional-grade equity intelligence.</b><br/>
  Combines deterministic mathematical technical analysis, real-time tick streaming, and generative multimodal LLMs to deliver real-time stock insights, automated pattern detection, and one-click PDF research memos.
</p>

---

### 🌐 Featured Market Data Provider
> 🌟 **Market Data Infrastructure**:
>
> ⚡ **[Equibles](https://equibles.com): stock market data API** — *Empowering developers, quantitative analysts, and fintech innovators with lightning-fast, dependable financial APIs, fundamental metrics, and institutional equity datasets.*
>
> [![Equibles Data API](https://img.shields.io/badge/Data_API-Equibles-00d4ff?style=flat-square&logo=databricks&logoColor=white)](https://equibles.com)
> [![Equibles Status](https://img.shields.io/badge/API_Status-Verified_Partner-00f5a0?style=flat-square)](https://equibles.com)

---

</div>

<br/>

## 📑 Table of Contents

- [✨ Core Capabilities](#-core-capabilities)
- [🏗️ System Architecture](#️-system-architecture)
- [📊 Feature Deep Dive](#-feature-deep-dive)
  - [1. Real-Time Quotes & Multi-Timeframe Charting](#1-real-time-quotes--multi-timeframe-charting)
  - [2. Algorithmic Technical Engine (Based on LR)](#2-algorithmic-technical-engine-based-on-lr)
  - [3. Gemini 2.0 Flash AI Intelligence](#3-gemini-20-flash-ai-intelligence)
  - [4. Institutional PDF Report Generator](#4-institutional-pdf-report-generator)
  - [5. Peer Comparison & Batch Valuation](#5-peer-comparison--batch-valuation)
- [💻 Tech Stack](#-tech-stack)
- [🚀 Quickstart & Installation](#-quickstart--installation)
- [⚙️ Environment Configuration](#️-environment-configuration)
- [📡 Comprehensive API Reference](#-comprehensive-api-reference)
- [📦 Deployment](#-deployment)
- [🛡️ Security & Privacy Notice](#️-security--privacy-notice)
- [🤝 Contributing & License](#-contributing--license)

<br/>

---

## ✨ Core Capabilities

<table>
  <tr>
    <td width="50%">
      <h3>📈 Live Precision Tick Engine</h3>
      <ul>
        <li>Real-time price quotes, spreads, daily high/low, open/close, and volume.</li>
        <li>Full global exchange coverage (supports dot-delimited international tickers such as <code>APL.AX</code>, <code>BHP.AX</code>).</li>
        <li>Sub-second in-memory LRU TTL caching layer to respect vendor rate limits.</li>
      </ul>
    </td>
    <td width="50%">
      <h3>📐 Mathematical Technical Engine</h3>
      <ul>
        <li>Native computation of <b>SMA-20</b>, <b>SMA-50</b>, <b>RSI-14</b>, and <b>MACD (12, 26, 9)</b>.</li>
        <li>Automated chart pattern recognition: <i>Golden Cross, Death Cross, Double Bottom, Bullish/Bearish Engulfing</i>.</li>
        <li>Proprietary <b>Stock Health Score (0–100)</b> and dynamic risk radar.</li>
      </ul>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <h3>🧠 Gemini 2.0 Flash AI Synergy</h3>
      <ul>
        <li><b>Context-Grounded Chatbot:</b> Ask complex questions scoped exclusively to live fundamentals and technicals.</li>
        <li><b>Live News Sentiment:</b> Automatic synthesis of recent press releases into structured bull/bear market outlooks.</li>
        <li><b>Dynamic Movement Explainer:</b> Generates real-time "Why is this stock moving?" breakdown.</li>
      </ul>
    </td>
    <td width="50%">
      <h3>📄 Institutional PDF Export</h3>
      <ul>
        <li>Produces publishable, C-level executive research dossiers in seconds.</li>
        <li>Custom vector styles with ReportLab, including technical scorecard tables, company balance sheet summaries, and AI executive briefs.</li>
        <li>Fully responsive dark-mode glassmorphic web interface.</li>
      </ul>
    </td>
  </tr>
</table>

<br/>

---

## 🏗️ System Architecture

```mermaid
flowchart TD
    subgraph Client["🖥️ Presentation Tier (Client Browser)"]
        UI["Glassmorphic Dark UI\n(HTML5 / CSS3 / Vanilla JS)"]
        Chart["Interactive Canvas\n(Chart.js v4.4)"]
        Store["Local Credential Vault\n(localStorage: Gemini Key)"]
    end

    subgraph Server["⚡ Application Tier (FastAPI v2.0)"]
        Router["FastAPI Gateway & Route Handlers"]
        Cache["In-Memory Cache Layer\n(30s Sliding TTL)"]
        Analytics["Technical Analytics Engine\n(Pandas / NumPy)"]
        GeminiClient["AI Synthesis Engine\n(Google Gemini 2.0 Flash)"]
        PDFGen["ReportLab Document Engine\n(Vector PDF Generator)"]
    end

    subgraph DataSources["🌐 Data Ingestion & API Layer"]
        Equibles["Equibles Financial API\n(Stock Market Data API)"]
        Finnhub["Finnhub REST API\n(Quotes & Company News)"]
        YFinance["Historical Engine\n(Candles & Fundamentals)"]
        GoogleAI["Google AI Studio\n(Generative Content API)"]
    end

    UI <-->|"JSON / REST HTTP"| Router
    Store -.->|"Client-side Authorization"| Router
    Router <--> Cache
    Cache <--> DataSources
    Router --> Analytics
    Router --> GeminiClient
    Router --> PDFGen
    GeminiClient <--> GoogleAI
    PDFGen -->|"Binary Stream (.pdf)"| UI
    Analytics -->|"Indicators & Patterns"| Router
    DataSources <--> Equibles
```

<br/>

---

## 📊 Feature Deep Dive

### 1. Real-Time Quotes & Multi-Timeframe Charting
- **Candlestick & Line Visuals**: Instant toggling across `1D` (5m), `1W` (15m), `1M` (60m), `3M` (Daily), `6M` (Daily), `1Y` (Daily), and `5Y` (Weekly).
- **Zero-Latency Search**: Real-time autocomplete search bar with fuzzy symbol/company matching.
- **Glassmorphic Metric Cards**: Displays real-time delta, percentage change, day range, and 52-week position.

### 2. Algorithmic Technical Engine (Based on LR)
Every indicator is computed purely via mathematical routines (without bloated dependencies) for instant speed:
- **Relative Strength Index (RSI - 14 Periods)**: Tracks overbought ($>70$) and oversold ($<30$) thresholds.
- **Moving Average Convergence Divergence (MACD)**: Fast EMA (12), Slow EMA (26), Signal Line (9), and momentum histogram.
- **Trend Classification**: Evaluates multi-layer SMA alignment to define trend status (`Bullish`, `Bearish`, `Sideways`).
- **Composite 0–100 Health Score**: Evaluates valuation multiples ($P/E$, $P/B$), momentum indicators, revenue growth, and debt leverage to deliver a consolidated score:
  - `80 – 100`: **Strong Bullish / Strong Health**
  - `60 – 79`: **Moderate Health / Positive Bias**
  - `40 – 59`: **Neutral / Fair Valuation**
  - `0 – 39`: **High Risk / Bearish Pressure**

### 3. Gemini 2.0 Flash AI Intelligence
- **Natural Language Technical Explanations**: Converts complex quantitative values like MACD crossovers and RSI divergences into human-readable rationale.
- **"Why is it moving?" Diagnosis**: Cross-analyzes today's intraday price deviation with fresh news feeds to pinpoint market catalysts.
- **Private Key Philosophy**: Your Google Gemini API Key is stored client-side in your personal browser's `localStorage` and sent over HTTPS only when invoking AI endpoints.

### 4. Institutional PDF Report Generator
- Click **Export PDF** to produce a publication-ready multi-page report:
  - Vector company branding and executive meta information.
  - Snapshot of live pricing and 52-week metrics.
  - Comprehensive fundamental ratios ($P/E$, $P/B$, $EPS$, $ROE$, $ROA$, $Debt/Equity$, Dividend Yield).
  - Algorithmic scorecard and automated risk warnings.
  - Full Gemini-generated investment summary memorandum.

### 5. Peer Comparison & Batch Valuation
- Query `/api/compare?symbols=NVDA,AAPL,MSFT,GOOGL` to pull instant side-by-side matrices comparing valuation multiples, revenue expansion, momentum signals, and proprietary health scores.

<br/>

---

## 💻 Tech Stack

<div align="center">

| Layer | Technologies |
|---|---|
| **Backend Framework** | ![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white) ![Uvicorn](https://img.shields.io/badge/Uvicorn-499848?style=flat-square&logo=gunicorn&logoColor=white) ![Python 3.10+](https://img.shields.io/badge/Python_3.10+-3776AB?style=flat-square&logo=python&logoColor=white) |
| **Data Engine & Math** | ![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat-square&logo=pandas&logoColor=white) ![NumPy](https://img.shields.io/badge/NumPy-013243?style=flat-square&logo=numpy&logoColor=white) ![ReportLab](https://img.shields.io/badge/ReportLab-FF9900?style=flat-square) |
| **Market Data Providers** | [**Equibles API**](https://equibles.com) • Finnhub • Yahoo Finance (yfinance) |
| **Artificial Intelligence** | ![Google Gemini](https://img.shields.io/badge/Google_Gemini_2.0_Flash-4285F4?style=flat-square&logo=googlegemini&logoColor=white) |
| **Frontend & Visualization** | ![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=flat-square&logo=html5&logoColor=white) ![CSS3](https://img.shields.io/badge/CSS3_Glassmorphism-1572B6?style=flat-square&logo=css3&logoColor=white) ![Vanilla JS](https://img.shields.io/badge/ES6_JavaScript-F7DF1E?style=flat-square&logo=javascript&logoColor=black) ![Chart.js](https://img.shields.io/badge/Chart.js_v4-FF6384?style=flat-square&logo=chartdotjs&logoColor=white) |

</div>

<br/>

---

## 🚀 Quickstart & Installation

Follow these steps to run StockIntel locally on your workstation in under 3 minutes:

### 1. Clone Repository
```bash
git clone https://github.com/your-username/StockIntel.git
cd StockIntel
```

### 2. Set Up Virtual Environment
```bash
# Windows (PowerShell)
python -m venv venv
.\venv\Scripts\Activate.ps1

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r backend/requirements.txt
```

### 4. Configure Environment Variables
Create a `.env` file in the root or `backend/` directory:
```env
FINNHUB_API_KEY=your_finnhub_api_key_here
```
*(Note: Fundamental data & historical charts work out-of-the-box via Yahoo Finance and Equibles. Finnhub powers real-time intraday quotes & live news headlines).*

### 5. Launch the Server
```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 6. Access the Dashboard
Open your favorite browser and visit:
```
http://localhost:8000
```
*(Interactive API documentation is also available at `http://localhost:8000/docs`)*

<br/>

---

## ⚙️ Environment Configuration

| Variable | Required | Default | Description |
|---|---|---|---|
| `FINNHUB_API_KEY` | Optional | `""` | Finnhub API key for live quotes and press feeds. (Falls back gracefully when omitted). |
| `PORT` | Optional | `8000` | Port on which the FastAPI Uvicorn ASGI server binds. |
| `PYTHON_VERSION` | Optional | `3.10.11` | Runtime configuration for cloud deployments (e.g. Render/Heroku). |

> 💡 **Gemini AI API Key**: To unlock AI features (chat, news analysis, indicator breakdown, PDF summary generation), click the ⚙️ **AI Settings** icon in the top navigation and paste your Gemini API Key. It is saved directly to your browser's private `localStorage`.

<br/>

---

## 📡 Comprehensive API Reference

All ticker routes support query parameters (`?symbol=`) allowing seamless querying of global assets with dots (e.g., `APL.AX`, `BRK.B`).

<details>
<summary><b>🔍 1. Market Data & Fundamentals</b> (Click to expand)</summary>

<br/>

#### `GET /api/search?q={query}`
Returns autocomplete company and ticker suggestions matching query string.
```json
[
  { "symbol": "NVDA", "description": "NVIDIA CORP", "type": "Common Stock" },
  { "symbol": "NVD.DE", "description": "NVIDIA CORP", "type": "Common Stock" }
]
```

#### `GET /api/quote?symbol={symbol}`
Returns real-time price quotes, changes, spread, and timestamp.
```json
{
  "current_price": 142.50,
  "high": 144.20,
  "low": 140.10,
  "open": 141.00,
  "previous_close": 140.00,
  "change": 2.50,
  "change_percent": 1.78,
  "timestamp": 1716492000
}
```

#### `GET /api/fundamentals?symbol={symbol}`
Retrieves balance sheet multiples, margins, and valuation metrics ($P/E$, $P/B$, $EPS$, Dividend Yield, Beta, etc.).

#### `GET /api/candles?symbol={symbol}&range={range}`
Returns historical candlestick metrics (`dates`, `open`, `high`, `low`, `close`, `volume`).
*Supported ranges: `1D`, `1W`, `1M`, `3M`, `6M`, `1Y`, `5Y`.*

</details>

<details>
<summary><b>📐 2. Technical Analysis & Screening</b> (Click to expand)</summary>

<br/>

#### `GET /api/analysis?symbol={symbol}`
Executes deterministic mathematical analysis and returns indicators, patterns, and composite health ratings:
```json
{
  "trend": "Bullish",
  "market_position": "Upper Range",
  "buy_opportunity": "Favorable",
  "future_outlook": "Positive",
  "stock_score": 84,
  "score_label": "Strong",
  "risks": [
    "High P/E ratio indicates premium valuation."
  ],
  "patterns": [
    { "name": "Golden Cross", "type": "Bullish", "description": "SMA-20 crossed above SMA-50." }
  ],
  "indicators": {
    "rsi": 58.42,
    "sma_20": 138.10,
    "sma_50": 132.40,
    "macd": 2.4510,
    "macd_signal": 1.9820,
    "macd_histogram": 0.4690
  },
  "label": "Based on LR"
}
```

#### `GET /api/compare?symbols=AAPL,MSFT,NVDA`
Fetches multi-asset comparative matrix for side-by-side benchmarking.

</details>

<details>
<summary><b>🧠 3. Gemini 2.0 Generative AI Endpoints</b> (Click to expand)</summary>

<br/>

#### `POST /api/ai/chat`
Interactive grounded chat answering financial questions strictly within the provided context.
- **Request Body**:
  ```json
  {
    "api_key": "YOUR_GEMINI_KEY",
    "message": "What is the primary risk factor for this stock?",
    "context": "PE: 35.2, Debt to Equity: 1.4, Trend: Bullish..."
  }
  ```

#### `POST /api/ai/news`
Synthesizes recent corporate news articles into structured sentiment, company situation, and highlights.

#### `POST /api/ai/summary`
Generates a comprehensive 5-paragraph investment memo covering valuation, technical trend, sentiment, and recommendation.

#### `POST /api/ai/why-moving`
Pinpoints whether current price movements are driven by technical levels, financial results, or macro news catalysts.

</details>

<details>
<summary><b>📄 4. ReportLab PDF Export</b> (Click to expand)</summary>

<br/>

#### `POST /api/export/pdf`
Streams an institutional-grade PDF memo (`application/pdf`) directly to the browser for instant download.

</details>

<br/>

---

## 📦 Deployment

### Deploy to Render
StockIntel includes a production-ready `render.yaml` blueprint:
1. Fork or push this repository to GitHub.
2. Sign in to [Render](https://render.com) and select **New + Blueprint**.
3. Connect your repository. Render automatically reads `render.yaml`:
   - **Build Command**: `pip install -r backend/requirements.txt`
   - **Start Command**: `cd backend && uvicorn main:app --host 0.0.0.0 --port $PORT`
4. Add your `FINNHUB_API_KEY` under the Environment Variables tab.

### Deploy with Docker
```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

<br/>

---

## 🛡️ Security & Privacy Notice

- **Zero Server-Side Storage of AI Credentials**: Your Google Gemini API Key is never recorded on the server disk or database. It remains client-side in your browser's private storage and is passed over standard encrypted HTTPS requests.
- **Strict Separation of Concerns**: All mathematical analysis is strictly deterministic and verifiable ("Based on LR"), while LLM-generated summaries are explicitly tagged with `"Based on AI"`.
- **Financial Disclaimer**: *StockIntel is built for educational, quantitative research, and informational purposes only. Nothing contained herein constitutes certified investment, financial, or tax advice.*

<br/>

---

## 🤝 Partners & Data Acknowledgments

Special recognition and credit to the data APIs and platforms powering StockIntel:

* **[Equibles](https://equibles.com)**: Leading-edge stock market data API, fundamental feeds, and financial metrics.
* **Finnhub Stock API**: Real-time quote streaming and company news.
* **Google Generative AI**: Gemini 2.0 Flash multimodal language intelligence.
* **Yahoo Finance**: Historical market candles and balance sheet filings.

<br/>

---

## 📜 License

Distributed under the **MIT License**. See `LICENSE` for further details.

<div align="center">

---

Built with ❤️ for quantitative traders, developers, and intelligent investors.

<b>[⬆ Back to Top](#-stockintel-v20)</b>

</div>
