"""
Technical Analysis Engine — calculates indicators and derives actionable insights.
Manual implementations for SMA, RSI, MACD (no pandas-ta dependency).
"""

import pandas as pd
import numpy as np


# ═══════════════════════════════════════════════════════════════
# MANUAL INDICATOR IMPLEMENTATIONS
# ═══════════════════════════════════════════════════════════════

def _sma(series: pd.Series, length: int) -> pd.Series:
    return series.rolling(window=length).mean()


def _ema(series: pd.Series, length: int) -> pd.Series:
    return series.ewm(span=length, adjust=False).mean()


def _rsi(series: pd.Series, length: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.where(delta > 0, 0.0)
    loss = -delta.where(delta < 0, 0.0)
    avg_gain = gain.ewm(com=length - 1, min_periods=length).mean()
    avg_loss = loss.ewm(com=length - 1, min_periods=length).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def _macd(series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9):
    ema_fast = _ema(series, fast)
    ema_slow = _ema(series, slow)
    macd_line = ema_fast - ema_slow
    signal_line = _ema(macd_line, signal)
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram


# ═══════════════════════════════════════════════════════════════
# MAIN ANALYSIS
# ═══════════════════════════════════════════════════════════════

def run_analysis(candle_data: dict, fundamentals: dict, quote: dict) -> dict:
    """
    Run full technical analysis on candle data + fundamentals.
    Returns trend, market position, buy opportunity, future outlook,
    stock score, risk level, detected chart patterns.
    """
    close = candle_data.get("close", [])
    if len(close) < 20:
        return _empty_result("Insufficient data for analysis")

    df = pd.DataFrame({
        "open": candle_data["open"],
        "high": candle_data["high"],
        "low": candle_data["low"],
        "close": candle_data["close"],
        "volume": candle_data["volume"],
    })

    # ── Indicators ──────────────────────────────────────────────
    df["sma_20"] = _sma(df["close"], 20)
    df["sma_50"] = _sma(df["close"], 50)
    df["rsi"] = _rsi(df["close"], 14)

    macd_line, signal_line, histogram = _macd(df["close"])
    df["MACD_12_26_9"] = macd_line
    df["MACDs_12_26_9"] = signal_line
    df["MACDh_12_26_9"] = histogram

    latest = df.iloc[-1]
    current_price = latest["close"]

    # ── Trend ───────────────────────────────────────────────────
    trend = _determine_trend(df, latest)

    # ── Market Position ─────────────────────────────────────────
    w52_high = fundamentals.get("52_week_high")
    w52_low = fundamentals.get("52_week_low")
    market_position = _market_position(current_price, w52_high, w52_low)

    # ── Buy Opportunity ─────────────────────────────────────────
    pe = fundamentals.get("pe_ratio")
    pb = fundamentals.get("pb_ratio")
    buy_opportunity = _buy_opportunity(pe, pb, latest.get("rsi"))

    # ── Future Outlook ──────────────────────────────────────────
    future_outlook = _future_outlook(trend, latest, df)

    # ── Stock Health Score 0-100 ────────────────────────────────
    score = _health_score(trend, market_position, buy_opportunity, future_outlook, fundamentals, latest)

    # ── Risk Detection ──────────────────────────────────────────
    risks = _detect_risks(fundamentals, trend, latest)

    # ── Chart Pattern Detection ─────────────────────────────────
    patterns = _detect_patterns(df)

    # ── Indicator values for frontend ───────────────────────────
    rsi_val = round(float(latest["rsi"]), 2) if pd.notna(latest.get("rsi")) else None
    sma20_val = round(float(latest["sma_20"]), 2) if pd.notna(latest.get("sma_20")) else None
    sma50_val = round(float(latest["sma_50"]), 2) if pd.notna(latest.get("sma_50")) else None

    macd_val = round(float(latest["MACD_12_26_9"]), 4) if pd.notna(latest.get("MACD_12_26_9")) else None
    macd_signal_val = round(float(latest["MACDs_12_26_9"]), 4) if pd.notna(latest.get("MACDs_12_26_9")) else None
    macd_hist_val = round(float(latest["MACDh_12_26_9"]), 4) if pd.notna(latest.get("MACDh_12_26_9")) else None

    return {
        "trend": trend,
        "market_position": market_position,
        "buy_opportunity": buy_opportunity,
        "future_outlook": future_outlook,
        "stock_score": score,
        "score_label": _score_label(score),
        "risks": risks,
        "patterns": patterns,
        "indicators": {
            "rsi": rsi_val,
            "sma_20": sma20_val,
            "sma_50": sma50_val,
            "macd": macd_val,
            "macd_signal": macd_signal_val,
            "macd_histogram": macd_hist_val,
        },
        "label": "Based on LR",
    }


# ═══════════════════════════════════════════════════════════════
# PRIVATE HELPERS
# ═══════════════════════════════════════════════════════════════

def _empty_result(msg):
    return {
        "trend": "Unknown", "market_position": "Unknown",
        "buy_opportunity": "Unknown", "future_outlook": "Unknown",
        "stock_score": 0, "score_label": "Insufficient Data",
        "risks": [msg], "patterns": [],
        "indicators": {}, "label": "Based on LR",
    }


def _determine_trend(df, latest):
    sma20 = latest.get("sma_20")
    sma50 = latest.get("sma_50")
    price = latest["close"]
    if pd.isna(sma20) or pd.isna(sma50):
        return "Sideways"
    if price > sma20 > sma50:
        return "Bullish"
    elif price < sma20 < sma50:
        return "Bearish"
    return "Sideways"


def _market_position(price, high52, low52):
    if high52 is None or low52 is None or price is None:
        return "Unknown"
    rng = high52 - low52
    if rng == 0:
        return "Stable"
    pct = (price - low52) / rng
    if pct >= 0.85:
        return "Near Peak"
    elif pct <= 0.15:
        return "Near Bottom"
    elif pct >= 0.6:
        return "Upper Range"
    elif pct <= 0.4:
        return "Lower Range"
    return "Mid Range"


def _buy_opportunity(pe, pb, rsi):
    score = 0
    count = 0
    if pe is not None:
        count += 1
        if pe < 15:
            score += 2
        elif pe < 25:
            score += 1
    if pb is not None:
        count += 1
        if pb < 1.5:
            score += 2
        elif pb < 3:
            score += 1
    if rsi is not None and not pd.isna(rsi):
        count += 1
        if rsi < 30:
            score += 2
        elif rsi < 45:
            score += 1
    if count == 0:
        return "Unknown"
    avg = score / count
    if avg >= 1.5:
        return "Undervalued"
    elif avg >= 0.8:
        return "Fair Value"
    return "Overvalued"


def _future_outlook(trend, latest, df):
    macd_hist = latest.get("MACDh_12_26_9")
    rsi = latest.get("rsi")

    bullish_signals = 0
    if trend == "Bullish":
        bullish_signals += 1
    if macd_hist is not None and not pd.isna(macd_hist) and macd_hist > 0:
        bullish_signals += 1
    if rsi is not None and not pd.isna(rsi) and 40 < rsi < 70:
        bullish_signals += 1

    if bullish_signals >= 2:
        return "Possible Uptrend"
    elif bullish_signals == 1:
        return "Moderate Growth"
    return "Possible Downtrend"


def _health_score(trend, mkt_pos, buy_opp, outlook, fundamentals, latest):
    score = 50  # baseline

    if trend == "Bullish":
        score += 15
    elif trend == "Bearish":
        score -= 15

    if mkt_pos in ("Near Bottom", "Lower Range"):
        score += 10
    elif mkt_pos == "Near Peak":
        score -= 5

    if buy_opp == "Undervalued":
        score += 10
    elif buy_opp == "Overvalued":
        score -= 10

    if outlook == "Possible Uptrend":
        score += 10
    elif outlook == "Possible Downtrend":
        score -= 10

    roe = fundamentals.get("roe")
    if roe is not None and roe > 15:
        score += 5
    rev_growth = fundamentals.get("revenue_growth")
    if rev_growth is not None and rev_growth > 10:
        score += 5
    profit_margin = fundamentals.get("profit_margin")
    if profit_margin is not None and profit_margin > 15:
        score += 5

    return max(0, min(100, score))


def _score_label(score):
    if score >= 80:
        return "Strong Buy"
    elif score >= 60:
        return "Buy"
    elif score >= 40:
        return "Hold"
    elif score >= 20:
        return "Risky"
    return "Avoid"


def _detect_risks(fundamentals, trend, latest):
    risks = []
    pe = fundamentals.get("pe_ratio")
    if pe is not None and pe > 40:
        risks.append(f"High PE ratio ({round(pe,1)})")
    rev = fundamentals.get("revenue_growth")
    if rev is not None and rev < 0:
        risks.append(f"Negative revenue growth ({round(rev,1)}%)")
    de = fundamentals.get("debt_to_equity")
    if de is not None and de > 2:
        risks.append(f"High debt-to-equity ({round(de,2)})")
    if trend == "Bearish":
        risks.append("Bearish technical trend")
    rsi = latest.get("rsi")
    if rsi is not None and not pd.isna(rsi) and rsi > 70:
        risks.append(f"RSI overbought ({round(float(rsi),1)})")
    if not risks:
        risks.append("No major risks detected")
    return risks


def _detect_patterns(df):
    """Simple heuristic pattern detection."""
    patterns = []
    if len(df) < 60:
        return patterns

    high = df["high"].values
    low = df["low"].values
    n = len(high)

    window = min(60, n)
    segment = high[-window:]
    peak_idx = []
    for i in range(2, len(segment) - 2):
        if segment[i] > segment[i-1] and segment[i] > segment[i-2] and \
           segment[i] > segment[i+1] and segment[i] > segment[i+2]:
            peak_idx.append((i, segment[i]))
    if len(peak_idx) >= 2:
        p1, p2 = peak_idx[-2][1], peak_idx[-1][1]
        if abs(p1 - p2) / max(p1, p2) < 0.03:
            patterns.append({
                "pattern": "Double Top",
                "implication": "Possible Reversal (Bearish)",
            })

    segment_low = low[-window:]
    valley_idx = []
    for i in range(2, len(segment_low) - 2):
        if segment_low[i] < segment_low[i-1] and segment_low[i] < segment_low[i-2] and \
           segment_low[i] < segment_low[i+1] and segment_low[i] < segment_low[i+2]:
            valley_idx.append((i, segment_low[i]))
    if len(valley_idx) >= 2:
        v1, v2 = valley_idx[-2][1], valley_idx[-1][1]
        if abs(v1 - v2) / max(v1, v2) < 0.03:
            patterns.append({
                "pattern": "Double Bottom",
                "implication": "Possible Reversal (Bullish)",
            })

    if len(peak_idx) >= 2 and len(valley_idx) >= 2:
        highs_flat = abs(peak_idx[-1][1] - peak_idx[-2][1]) / max(peak_idx[-1][1], 1) < 0.02
        lows_rising = valley_idx[-1][1] > valley_idx[-2][1]
        if highs_flat and lows_rising:
            patterns.append({
                "pattern": "Ascending Triangle",
                "implication": "Possible Breakout (Bullish)",
            })
        lows_flat = abs(valley_idx[-1][1] - valley_idx[-2][1]) / max(valley_idx[-1][1], 1) < 0.02
        highs_falling = peak_idx[-1][1] < peak_idx[-2][1]
        if lows_flat and highs_falling:
            patterns.append({
                "pattern": "Descending Triangle",
                "implication": "Possible Breakdown (Bearish)",
            })

    if not patterns:
        patterns.append({
            "pattern": "No clear pattern detected",
            "implication": "Continue monitoring",
        })

    return patterns
