"""
FastAPI application — StockIntel v2
All symbol routes use query params (?symbol=) to support tickers with dots (APL.AX, BHP.AX etc.)
"""

from fastapi import FastAPI, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response, HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, Dict, Any
import time, json, os, pathlib
from datetime import datetime, timedelta

from api_connectors.finnhub_client import (
    get_quote, get_company_profile, get_basic_financials,
    get_candles, get_company_news, search_symbol
)
from analytics_engine.technicals import run_analysis
from ai_module.gemini_client import (
    analyze_news, chat, investment_summary,
    explain_indicators, explain_market_movement
)
from pdf_export.generator import generate_report

app = FastAPI(title="StockIntel API v2", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Serve Frontend Static Files ────────────────────────────────
FRONTEND_DIR = pathlib.Path(__file__).resolve().parent.parent / "frontend"
app.mount("/css", StaticFiles(directory=str(FRONTEND_DIR / "css")), name="css")
app.mount("/js", StaticFiles(directory=str(FRONTEND_DIR / "js")), name="js")


@app.get("/", response_class=HTMLResponse)
def serve_frontend():
    index_path = FRONTEND_DIR / "index.html"
    return index_path.read_text(encoding="utf-8")


# ═══════════════════════════════════════════════════════════════
# IN-MEMORY CACHE (30-second TTL)
# ═══════════════════════════════════════════════════════════════
_cache: Dict[str, Any] = {}
CACHE_TTL = 30


def _cache_get(key: str):
    entry = _cache.get(key)
    if entry and (time.time() - entry["ts"]) < CACHE_TTL:
        return entry["data"]
    return None


def _cache_set(key: str, data: Any):
    _cache[key] = {"ts": time.time(), "data": data}
    if len(_cache) > 500:
        cutoff = time.time() - CACHE_TTL
        to_del = [k for k, v in _cache.items() if v["ts"] < cutoff]
        for k in to_del:
            del _cache[k]


def cached(key: str, fn):
    result = _cache_get(key)
    if result is not None:
        return result
    result = fn()
    _cache_set(key, result)
    return result


def _ts(days_ago: int) -> int:
    return int((datetime.now() - timedelta(days=days_ago)).timestamp())


# ═══════════════════════════════════════════════════════════════
# ROUTES — all use ?symbol= query param (supports dots in tickers)
# ═══════════════════════════════════════════════════════════════

@app.get("/api/search")
def api_search(q: str = Query(...)):
    key = f"search:{q.lower()}"
    return cached(key, lambda: search_symbol(q))


@app.get("/api/quote")
def api_quote(symbol: str = Query(...)):
    key = f"quote:{symbol.upper()}"
    return cached(key, lambda: get_quote(symbol))


@app.get("/api/profile")
def api_profile(symbol: str = Query(...)):
    key = f"profile:{symbol.upper()}"
    return cached(key, lambda: get_company_profile(symbol))


@app.get("/api/fundamentals")
def api_fundamentals(symbol: str = Query(...)):
    key = f"fund:{symbol.upper()}"
    return cached(key, lambda: get_basic_financials(symbol))


@app.get("/api/candles")
def api_candles(symbol: str = Query(...), range: str = "1M"):
    resolution_map = {
        "1D": ("5",  1),
        "1W": ("15", 7),
        "1M": ("60", 30),
        "3M": ("D",  90),
        "6M": ("D",  180),
        "1Y": ("D",  365),
        "5Y": ("W",  1825),
    }
    res, days = resolution_map.get(range, ("D", 30))
    now = int(datetime.now().timestamp())
    from_ts = _ts(days)
    key = f"candles:{symbol.upper()}:{range}"
    return cached(key, lambda: get_candles(symbol, res, from_ts, now))


@app.get("/api/news")
def api_news(symbol: str = Query(...)):
    key = f"news:{symbol.upper()}"
    today = datetime.now().strftime("%Y-%m-%d")
    from_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    return cached(key, lambda: get_company_news(symbol, from_date, today))


@app.get("/api/analysis")
def api_analysis(symbol: str = Query(...)):
    key = f"analysis:{symbol.upper()}"
    result = _cache_get(key)
    if result:
        return result
    now = int(datetime.now().timestamp())
    candles   = get_candles(symbol, "D", _ts(365), now)
    fundamentals = get_basic_financials(symbol)
    quote     = get_quote(symbol)
    result    = run_analysis(candles, fundamentals, quote)
    _cache_set(key, result)
    return result


@app.get("/api/performance")
def api_performance(symbol: str = Query(...)):
    key = f"perf:{symbol.upper()}"
    cached_val = _cache_get(key)
    if cached_val:
        return cached_val

    now = int(datetime.now().timestamp())
    candles = get_candles(symbol, "D", _ts(400), now)
    closes  = candles.get("close", [])
    dates   = candles.get("dates", [])

    if not closes:
        return {"daily": None, "weekly": None, "monthly": None, "yearly": None}

    current = closes[-1]

    def _pct(old):
        return round(((current - old) / old) * 100, 2) if old and old != 0 else None

    def _close_ago(days):
        target = time.time() - days * 86400
        for i in range(len(dates) - 1, -1, -1):
            if dates[i] <= target:
                return closes[i]
        return closes[0] if closes else None

    result = {
        "current": current,
        "daily":   _pct(_close_ago(1)),
        "weekly":  _pct(_close_ago(7)),
        "monthly": _pct(_close_ago(30)),
        "yearly":  _pct(_close_ago(365)),
    }
    _cache_set(key, result)
    return result


@app.get("/api/quotes/batch")
def api_batch_quotes(symbols: str = Query(...)):
    sym_list = [s.strip().upper() for s in symbols.split(",") if s.strip()]
    results  = {}
    for s in sym_list[:20]:
        key = f"quote:{s}"
        results[s] = cached(key, lambda sym=s: get_quote(sym))
    return results


@app.get("/api/compare")
def api_compare(symbols: str = Query(...)):
    sym_list = [s.strip().upper() for s in symbols.split(",") if s.strip()][:5]
    result   = {}
    now      = int(datetime.now().timestamp())
    for s in sym_list:
        fund    = cached(f"fund:{s}",    lambda sym=s: get_basic_financials(sym))
        quote   = cached(f"quote:{s}",   lambda sym=s: get_quote(sym))
        profile = cached(f"profile:{s}", lambda sym=s: get_company_profile(sym))
        analysis= _cache_get(f"analysis:{s}")
        if not analysis:
            candles  = get_candles(s, "D", _ts(365), now)
            analysis = run_analysis(candles, fund, quote)
            _cache_set(f"analysis:{s}", analysis)
        result[s] = {
            "name":          profile.get("name", s),
            "logo":          profile.get("logo"),
            "current_price": quote.get("current_price"),
            "change_percent":quote.get("change_percent"),
            "market_cap":    fund.get("market_cap"),
            "pe_ratio":      fund.get("pe_ratio"),
            "revenue_growth":fund.get("revenue_growth"),
            "stock_score":   analysis.get("stock_score"),
            "score_label":   analysis.get("score_label"),
            "trend":         analysis.get("trend"),
        }
    return result


# ═══════════════════════════════════════════════════════════════
# AI ENDPOINTS
# ═══════════════════════════════════════════════════════════════

class AINewsRequest(BaseModel):
    api_key: str
    symbol:  str

@app.post("/api/ai/news")
def api_ai_news(req: AINewsRequest):
    if not req.api_key:
        raise HTTPException(400, "Gemini API key required")
    profile  = get_company_profile(req.symbol)
    name     = profile.get("name", req.symbol)
    today    = datetime.now().strftime("%Y-%m-%d")
    from_d   = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    articles = get_company_news(req.symbol, from_d, today)
    result   = analyze_news(req.api_key, name, articles)
    result["label"] = "Based on AI"
    return result


class ChatRequest(BaseModel):
    api_key: str
    message: str
    context: str

@app.post("/api/ai/chat")
def api_ai_chat(req: ChatRequest):
    if not req.api_key:
        raise HTTPException(400, "Gemini API key required")
    reply = chat(req.api_key, req.message, req.context)
    return {"reply": reply, "label": "Based on AI"}


class SummaryRequest(BaseModel):
    api_key: str
    symbol:  str

@app.post("/api/ai/summary")
def api_ai_summary(req: SummaryRequest):
    if not req.api_key:
        raise HTTPException(400, "Gemini API key required")
    profile      = get_company_profile(req.symbol)
    name         = profile.get("name", req.symbol)
    fundamentals = get_basic_financials(req.symbol)
    now          = int(datetime.now().timestamp())
    candles      = get_candles(req.symbol, "D", _ts(365), now)
    quote        = get_quote(req.symbol)
    technicals   = run_analysis(candles, fundamentals, quote)
    today        = datetime.now().strftime("%Y-%m-%d")
    from_d       = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    articles     = get_company_news(req.symbol, from_d, today)
    news_analysis= analyze_news(req.api_key, name, articles)
    summary      = investment_summary(req.api_key, name, fundamentals, technicals, news_analysis)
    return {"summary": summary, "label": "Based on AI"}


class IndicatorExplainRequest(BaseModel):
    api_key:    str
    symbol:     str
    indicators: dict

@app.post("/api/ai/explain-indicators")
def api_explain_indicators(req: IndicatorExplainRequest):
    if not req.api_key:
        raise HTTPException(400, "Gemini API key required")
    result = explain_indicators(req.api_key, req.symbol, req.indicators)
    result["label"] = "Based on AI"
    return result


class MovementRequest(BaseModel):
    api_key: str
    symbol:  str

@app.post("/api/ai/why-moving")
def api_why_moving(req: MovementRequest):
    if not req.api_key:
        raise HTTPException(400, "Gemini API key required")
    profile      = get_company_profile(req.symbol)
    name         = profile.get("name", req.symbol)
    quote        = get_quote(req.symbol)
    fundamentals = get_basic_financials(req.symbol)
    now          = int(datetime.now().timestamp())
    candles      = get_candles(req.symbol, "D", _ts(365), now)
    analysis     = run_analysis(candles, fundamentals, quote)
    today        = datetime.now().strftime("%Y-%m-%d")
    from_d       = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    articles     = get_company_news(req.symbol, from_d, today)
    explanation  = explain_market_movement(req.api_key, name, quote, analysis, articles)
    return {"explanation": explanation, "label": "Based on AI"}


class PDFRequest(BaseModel):
    api_key: Optional[str] = None
    symbol:  str

@app.post("/api/export/pdf")
def api_export_pdf(req: PDFRequest):
    profile      = get_company_profile(req.symbol)
    name         = profile.get("name", req.symbol)
    quote        = get_quote(req.symbol)
    fundamentals = get_basic_financials(req.symbol)
    now          = int(datetime.now().timestamp())
    candles      = get_candles(req.symbol, "D", _ts(365), now)
    technicals   = run_analysis(candles, fundamentals, quote)
    news_analysis= {}
    ai_summary   = ""
    if req.api_key:
        today    = datetime.now().strftime("%Y-%m-%d")
        from_d   = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
        articles = get_company_news(req.symbol, from_d, today)
        news_analysis = analyze_news(req.api_key, name, articles)
        ai_summary    = investment_summary(req.api_key, name, fundamentals, technicals, news_analysis)
    pdf_bytes = generate_report(name, req.symbol, quote, fundamentals, technicals, news_analysis, ai_summary)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{req.symbol}_report.pdf"'}
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
