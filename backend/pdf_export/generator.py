"""
PDF Report Generator — creates a professional stock analysis report.
"""

import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from datetime import datetime


DARK_BG = HexColor("#1a1a2e")
ACCENT = HexColor("#00d4ff")
TEXT_COLOR = HexColor("#333333")
LIGHT_GRAY = HexColor("#f0f0f5")
WHITE = HexColor("#ffffff")


def generate_report(company_name: str, symbol: str, quote: dict,
                    fundamentals: dict, technicals: dict,
                    news_analysis: dict, ai_summary: str) -> bytes:
    """Generate a PDF analysis report and return its bytes."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            topMargin=20*mm, bottomMargin=20*mm,
                            leftMargin=15*mm, rightMargin=15*mm)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle("Title2", parent=styles["Title"],
                                  fontSize=22, textColor=DARK_BG,
                                  spaceAfter=4*mm)
    subtitle_style = ParagraphStyle("Subtitle2", parent=styles["Normal"],
                                     fontSize=11, textColor=HexColor("#888888"),
                                     spaceAfter=6*mm, alignment=TA_CENTER)
    heading_style = ParagraphStyle("H2", parent=styles["Heading2"],
                                    fontSize=14, textColor=DARK_BG,
                                    spaceBefore=6*mm, spaceAfter=3*mm)
    body_style = ParagraphStyle("Body2", parent=styles["Normal"],
                                 fontSize=10, textColor=TEXT_COLOR,
                                 leading=14)
    label_style = ParagraphStyle("Label", parent=styles["Normal"],
                                  fontSize=8, textColor=HexColor("#999999"),
                                  spaceBefore=2*mm)

    elements = []

    # ── Title ───────────────────────────────────────────────────
    elements.append(Paragraph(f"{company_name} ({symbol})", title_style))
    elements.append(Paragraph(
        f"Stock Intelligence Report — {datetime.now().strftime('%B %d, %Y')}",
        subtitle_style))
    elements.append(HRFlowable(width="100%", thickness=1, color=ACCENT))
    elements.append(Spacer(1, 4*mm))

    # ── Quote Summary ───────────────────────────────────────────
    elements.append(Paragraph("Current Quote", heading_style))
    quote_data = [
        ["Price", "Change", "Change %", "High", "Low"],
        [
            _fmt(quote.get("current_price")),
            _fmt(quote.get("change")),
            _fmt(quote.get("change_percent"), suffix="%"),
            _fmt(quote.get("high")),
            _fmt(quote.get("low")),
        ]
    ]
    elements.append(_make_table(quote_data))
    elements.append(Spacer(1, 3*mm))

    # ── Fundamentals ────────────────────────────────────────────
    elements.append(Paragraph("Fundamental Metrics", heading_style))
    fund_data = [
        ["PE Ratio", "EPS", "P/B Ratio", "ROE", "ROA"],
        [
            _fmt(fundamentals.get("pe_ratio")),
            _fmt(fundamentals.get("eps")),
            _fmt(fundamentals.get("pb_ratio")),
            _fmt(fundamentals.get("roe"), suffix="%"),
            _fmt(fundamentals.get("roa"), suffix="%"),
        ],
        ["D/E Ratio", "Rev Growth", "Profit Margin", "Div Yield", "Beta"],
        [
            _fmt(fundamentals.get("debt_to_equity")),
            _fmt(fundamentals.get("revenue_growth"), suffix="%"),
            _fmt(fundamentals.get("profit_margin"), suffix="%"),
            _fmt(fundamentals.get("dividend_yield"), suffix="%"),
            _fmt(fundamentals.get("beta")),
        ],
    ]
    elements.append(_make_table(fund_data))
    elements.append(Spacer(1, 3*mm))

    # ── Technical Analysis (LR) ─────────────────────────────────
    elements.append(Paragraph("Technical Analysis", heading_style))
    elements.append(Paragraph(f"<b>Based on LR</b>", label_style))
    tech_rows = [
        ["Metric", "Value"],
        ["Trend", technicals.get("trend", "N/A")],
        ["Market Position", technicals.get("market_position", "N/A")],
        ["Buy Opportunity", technicals.get("buy_opportunity", "N/A")],
        ["Future Outlook", technicals.get("future_outlook", "N/A")],
        ["Stock Score", f'{technicals.get("stock_score", 0)} / 100 — {technicals.get("score_label", "")}'],
    ]
    elements.append(_make_table(tech_rows))
    elements.append(Spacer(1, 2*mm))

    # Risks
    risks = technicals.get("risks", [])
    if risks:
        elements.append(Paragraph("Risk Factors", heading_style))
        for r in risks:
            elements.append(Paragraph(f"• {r}", body_style))
    elements.append(Spacer(1, 2*mm))

    # Patterns
    patterns = technicals.get("patterns", [])
    if patterns:
        elements.append(Paragraph("Chart Patterns", heading_style))
        for p in patterns:
            elements.append(Paragraph(
                f'• {p.get("pattern", "N/A")} — {p.get("implication", "")}', body_style))
    elements.append(Spacer(1, 4*mm))

    # ── AI News Analysis ────────────────────────────────────────
    elements.append(HRFlowable(width="100%", thickness=0.5, color=ACCENT))
    elements.append(Paragraph("AI News Analysis", heading_style))
    elements.append(Paragraph(f"<b>Based on AI</b>", label_style))
    if news_analysis:
        elements.append(Paragraph(
            f'<b>Company Status:</b> {news_analysis.get("company_status", "N/A")}', body_style))
        elements.append(Spacer(1, 1*mm))
        elements.append(Paragraph(
            f'<b>News Sentiment:</b> {news_analysis.get("news_sentiment", "N/A")}', body_style))
        elements.append(Spacer(1, 1*mm))
        elements.append(Paragraph(
            f'<b>Market Outlook:</b> {news_analysis.get("market_outlook", "N/A")}', body_style))
    elements.append(Spacer(1, 4*mm))

    # ── AI Investment Summary ───────────────────────────────────
    elements.append(Paragraph("AI Investment Summary", heading_style))
    elements.append(Paragraph(f"<b>Based on AI</b>", label_style))
    if ai_summary:
        for line in ai_summary.split("\n"):
            if line.strip():
                elements.append(Paragraph(line.strip(), body_style))
                elements.append(Spacer(1, 1*mm))
    elements.append(Spacer(1, 6*mm))

    # ── Footer ──────────────────────────────────────────────────
    elements.append(HRFlowable(width="100%", thickness=0.5, color=LIGHT_GRAY))
    elements.append(Paragraph(
        "Disclaimer: This report is for informational purposes only and does not constitute financial advice.",
        ParagraphStyle("Disc", parent=styles["Normal"], fontSize=7,
                       textColor=HexColor("#aaaaaa"), alignment=TA_CENTER)))

    doc.build(elements)
    return buf.getvalue()


def _fmt(val, suffix=""):
    if val is None:
        return "N/A"
    if isinstance(val, float):
        return f"{val:,.2f}{suffix}"
    return f"{val}{suffix}"


def _make_table(data):
    t = Table(data, hAlign="LEFT")
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), DARK_BG),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("GRID", (0, 0), (-1, -1), 0.5, LIGHT_GRAY),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, HexColor("#f8f8fc")]),
    ]
    t.setStyle(TableStyle(style))
    return t
