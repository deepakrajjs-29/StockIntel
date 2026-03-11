"""
API Client — uses yfinance for historical data + fundamentals (free, no key needed)
and Finnhub for real-time quote, company profile, and news.
"""

import finnhub
import yfinance as yf
import os
import time
from dotenv import load_dotenv
from datetime import datetime, timedelta

load_dotenv()
FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY", "")


def _fc():
    return finnhub.Client(api_key=FINNHUB_API_KEY)


# ── Quote (Finnhub — real-time) ──────────────────────────────────
def get_quote(symbol: str) -> dict:
    try:
        raw = _fc().quote(symbol.upper())
        return {
            "current_price": raw.get("c"),
            "high": raw.get("h"),
            "low": raw.get("l"),
            "open": raw.get("o"),
            "previous_close": raw.get("pc"),
            "change": raw.get("d"),
            "change_percent": raw.get("dp"),
            "timestamp": raw.get("t"),
        }
    except Exception:
        # Fallback to yfinance
        tk = yf.Ticker(symbol.upper())
        info = tk.fast_info
        price = getattr(info, "last_price", None)
        prev = getattr(info, "previous_close", None)
        chg = round(price - prev, 4) if price and prev else None
        chg_pct = round((chg / prev) * 100, 4) if chg and prev else None
        return {
            "current_price": price,
            "high": getattr(info, "day_high", None),
            "low": getattr(info, "day_low", None),
            "open": getattr(info, "open", None),
            "previous_close": prev,
            "change": chg,
            "change_percent": chg_pct,
            "timestamp": int(time.time()),
        }


# ── Company Profile (Finnhub) with yfinance fallback ────────────
def get_company_profile(symbol: str) -> dict:
    try:
        raw = _fc().company_profile2(symbol=symbol.upper())
        if raw and raw.get("name"):
            return {
                "name": raw.get("name"),
                "ticker": raw.get("ticker"),
                "country": raw.get("country"),
                "currency": raw.get("currency"),
                "exchange": raw.get("exchange"),
                "industry": raw.get("finnhubIndustry"),
                "ipo_date": raw.get("ipo"),
                "logo": raw.get("logo"),
                "market_cap": raw.get("marketCapitalization"),
                "web_url": raw.get("weburl"),
            }
    except Exception:
        pass

    # Fallback to yfinance
    try:
        info = yf.Ticker(symbol.upper()).info
        return {
            "name": info.get("longName", symbol),
            "ticker": symbol.upper(),
            "country": info.get("country"),
            "currency": info.get("currency"),
            "exchange": info.get("exchange"),
            "industry": info.get("industry"),
            "ipo_date": None,
            "logo": info.get("logo_url"),
            "market_cap": info.get("marketCap"),
            "web_url": info.get("website"),
        }
    except Exception:
        return {"name": symbol.upper(), "ticker": symbol.upper()}


# ── Fundamentals — yfinance primary (richer & free) ─────────────
def get_basic_financials(symbol: str) -> dict:
    try:
        info = yf.Ticker(symbol.upper()).info
        return {
            "pe_ratio": info.get("trailingPE"),
            "eps": info.get("trailingEps"),
            "book_value": info.get("bookValue"),
            "pb_ratio": info.get("priceToBook"),
            "roe": round(info["returnOnEquity"] * 100, 2) if info.get("returnOnEquity") else None,
            "roa": round(info["returnOnAssets"] * 100, 2) if info.get("returnOnAssets") else None,
            "debt_to_equity": info.get("debtToEquity"),
            "revenue_growth": round(info["revenueGrowth"] * 100, 2) if info.get("revenueGrowth") else None,
            "profit_margin": round(info["profitMargins"] * 100, 2) if info.get("profitMargins") else None,
            "dividend_yield": round(info["dividendYield"] * 100, 2) if info.get("dividendYield") else None,
            "beta": info.get("beta"),
            "52_week_high": info.get("fiftyTwoWeekHigh"),
            "52_week_low": info.get("fiftyTwoWeekLow"),
            "10_day_avg_volume": info.get("averageVolume10days"),
            "market_cap": info.get("marketCap"),
            "forward_pe": info.get("forwardPE"),
            "peg_ratio": info.get("pegRatio"),
            "revenue": info.get("totalRevenue"),
        }
    except Exception as e:
        return {}


# ── Historical Candles — yfinance (free, full history) ──────────
def get_candles(symbol: str, resolution: str, from_ts: int, to_ts: int) -> dict:
    """
    resolution map from frontend range labels:
      "1D" → 5m interval, 1 day
      "1W" → 15m interval, 5 days
      "1M" → 1h interval, 1 month
      "3M" → 1d interval, 3 months
      "6M" → 1d interval, 6 months
      "1Y" → 1d interval, 1 year
      "5Y" → 1wk interval, 5 years
    """
    # Map resolution string (from original Finnhub format) to yfinance params
    interval_map = {
        "5":  ("5m",  "1d"),
        "15": ("15m", "5d"),
        "60": ("1h",  "1mo"),
        "D":  ("1d",  None),  # date range from timestamps
        "W":  ("1wk", None),
    }

    interval, period = interval_map.get(resolution, ("1d", None))

    try:
        tk = yf.Ticker(symbol.upper())
        if period:
            df = tk.history(period=period, interval=interval)
        else:
            start = datetime.utcfromtimestamp(from_ts).strftime("%Y-%m-%d")
            end = datetime.utcfromtimestamp(to_ts).strftime("%Y-%m-%d")
            df = tk.history(start=start, end=end, interval=interval)

        if df.empty:
            return {"dates": [], "open": [], "high": [], "low": [], "close": [], "volume": []}

        df = df.reset_index()
        # Column might be "Datetime" or "Date"
        date_col = "Datetime" if "Datetime" in df.columns else "Date"
        timestamps = [int(d.timestamp()) for d in df[date_col]]

        return {
            "dates": timestamps,
            "open":  [round(v, 4) for v in df["Open"].tolist()],
            "high":  [round(v, 4) for v in df["High"].tolist()],
            "low":   [round(v, 4) for v in df["Low"].tolist()],
            "close": [round(v, 4) for v in df["Close"].tolist()],
            "volume":[int(v) for v in df["Volume"].tolist()],
        }
    except Exception as e:
        print(f"yfinance candle error for {symbol}: {e}")
        return {"dates": [], "open": [], "high": [], "low": [], "close": [], "volume": []}


# ── Company News (Finnhub) ───────────────────────────────────────
def get_company_news(symbol: str, from_date: str, to_date: str) -> list:
    try:
        articles = _fc().company_news(symbol.upper(), _from=from_date, to=to_date)
        results = []
        for a in articles[:15]:
            results.append({
                "headline": a.get("headline"),
                "summary": a.get("summary"),
                "source": a.get("source"),
                "url": a.get("url"),
                "datetime": a.get("datetime"),
                "image": a.get("image"),
            })
        return results
    except Exception:
        # yfinance news fallback
        try:
            news = yf.Ticker(symbol.upper()).news or []
            return [{
                "headline": n.get("title"),
                "summary": n.get("summary", ""),
                "source": n.get("publisher", ""),
                "url": n.get("link", ""),
                "datetime": n.get("providerPublishTime"),
                "image": None,
            } for n in news[:12]]
        except Exception:
            return []


# ── Symbol Search (Finnhub) ──────────────────────────────────────
def search_symbol(query: str) -> list:
    try:
        raw = _fc().symbol_lookup(query)
        return [{
            "symbol": item.get("symbol"),
            "description": item.get("description"),
            "type": item.get("type"),
        } for item in raw.get("result", [])[:10]]
    except Exception:
        # yfinance search fallback
        try:
            results = yf.Search(query, max_results=8)
            quotes = results.quotes or []
            return [{
                "symbol": q.get("symbol"),
                "description": q.get("longname") or q.get("shortname", ""),
                "type": q.get("quoteType", ""),
            } for q in quotes]
        except Exception:
            return []
