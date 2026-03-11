"""
Gemini AI Client v2 — adds indicator explanation and market movement explanation.
"""

import google.generativeai as genai
import json


def _configure(api_key: str):
    genai.configure(api_key=api_key)


def _model(api_key: str):
    _configure(api_key)
    return genai.GenerativeModel("gemini-2.0-flash")


def analyze_news(api_key: str, company_name: str, news_articles: list) -> dict:
    model = _model(api_key)
    headlines = "\n".join(
        [f"- {a.get('headline', '')} — {a.get('summary', '')}" for a in news_articles[:10]]
    )
    prompt = f"""You are a senior financial analyst. Analyze the following recent news headlines and summaries for **{company_name}**.

NEWS:
{headlines}

Provide your analysis in the following JSON format (return ONLY valid JSON, no markdown):
{{
  "company_status": "A 2-3 sentence summary of the company current situation based on news.",
  "news_sentiment": "Positive | Neutral | Negative",
  "market_outlook": "A 2-3 sentence outlook for the company based on the news.",
  "key_highlights": ["highlight 1", "highlight 2", "highlight 3"]
}}
"""
    try:
        response = model.generate_content(prompt)
        text = response.text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            text = text.rsplit("```", 1)[0]
        return json.loads(text)
    except Exception as e:
        return {
            "company_status": f"AI analysis unavailable: {str(e)}",
            "news_sentiment": "Unknown",
            "market_outlook": "Unable to determine.",
            "key_highlights": [],
        }


def chat(api_key: str, user_message: str, context: str) -> str:
    model = _model(api_key)
    prompt = f"""You are an expert stock market AI assistant on a premium financial intelligence platform.
You answer questions about stocks based only on the context provided.
Always be clear, concise, and professional. If the context doesn't contain enough information, say so.

CONTEXT:
{context}

USER QUESTION:
{user_message}

Provide a helpful, detailed answer. End with "Based on AI" on a new line."""
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"AI response unavailable. Error: {str(e)}"


def investment_summary(api_key: str, company_name: str, fundamentals: dict,
                       technicals: dict, news_analysis: dict) -> str:
    model = _model(api_key)
    prompt = f"""You are a senior financial analyst. Generate a comprehensive investment summary for **{company_name}**.

FUNDAMENTAL DATA:
{fundamentals}

TECHNICAL ANALYSIS:
{technicals}

NEWS ANALYSIS:
{news_analysis}

Write a professional 4-6 paragraph investment summary covering:
1. Current valuation and financial health
2. Technical trend analysis
3. Market sentiment from news
4. Risk factors
5. Overall investment recommendation

End with "Based on AI" on a new line."""
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"AI summary unavailable. Error: {str(e)}"


def explain_indicators(api_key: str, symbol: str, indicators: dict) -> dict:
    """Generate plain-English AI explanation for each technical indicator."""
    model = _model(api_key)

    rsi = indicators.get("rsi")
    sma20 = indicators.get("sma_20")
    sma50 = indicators.get("sma_50")
    macd = indicators.get("macd")
    macd_hist = indicators.get("macd_histogram")
    trend = indicators.get("trend")

    prompt = f"""You are an expert technical analyst. Explain each of the following technical indicators for stock {symbol} in simple, professional language.

Indicators:
- RSI (14): {rsi}
- SMA 20: {sma20}
- SMA 50: {sma50}
- MACD: {macd}
- MACD Histogram: {macd_hist}
- Trend: {trend}

Return ONLY valid JSON (no markdown) with this exact format:
{{
  "rsi": "1-2 sentence plain English explanation of what this RSI value means",
  "sma": "1-2 sentence explanation of what SMA 20 vs SMA 50 means for this stock",
  "macd": "1-2 sentence explanation of what the MACD value/histogram indicates",
  "trend": "1-2 sentence explanation of the overall trend"
}}
"""
    try:
        response = model.generate_content(prompt)
        text = response.text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            text = text.rsplit("```", 1)[0]
        return json.loads(text)
    except Exception as e:
        return {
            "rsi": "Explanation unavailable.",
            "sma": "Explanation unavailable.",
            "macd": "Explanation unavailable.",
            "trend": "Explanation unavailable.",
        }


def explain_market_movement(api_key: str, company_name: str, quote: dict,
                             analysis: dict, news_articles: list) -> str:
    """Explain why the stock is moving based on data and news."""
    model = _model(api_key)

    headlines = "\n".join(
        [f"- {a.get('headline', '')}" for a in news_articles[:8]]
    )

    prompt = f"""You are a professional financial analyst. Explain why **{company_name}** stock is currently moving the way it is.

CURRENT DATA:
- Price Change Today: {quote.get('change', 'N/A')} ({quote.get('change_percent', 'N/A')}%)
- Current Price: {quote.get('current_price', 'N/A')}
- Technical Trend: {analysis.get('trend', 'N/A')}
- RSI: {analysis.get('indicators', {}).get('rsi', 'N/A')}
- MACD Histogram: {analysis.get('indicators', {}).get('macd_histogram', 'N/A')}
- Stock Score: {analysis.get('stock_score', 'N/A')}/100

RECENT NEWS:
{headlines}

Write a clear, professional 3-4 paragraph explanation of what is driving this stock's movement. 
Focus on: fundamental factors, technical signals, and news-driven sentiment.
End with "Based on AI" on a new line."""
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"AI explanation unavailable. Error: {str(e)}"
