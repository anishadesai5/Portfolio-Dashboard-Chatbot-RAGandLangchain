"""
ai-agent/docs/create_policy_pdf.py
Generates ai-agent/docs/investment_policy.pdf using fpdf2.

Run:
    python ai-agent/docs/create_policy_pdf.py
"""

import os
from fpdf import FPDF, XPos, YPos

OUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "investment_policy.pdf")

NL = XPos.LMARGIN   # reset X to left margin after cell
NR = YPos.NEXT      # move Y to next line


def build():
    pdf = FPDF(orientation="P", unit="mm", format="A4")
    pdf.set_margins(left=20, top=15, right=20)
    pdf.set_auto_page_break(auto=True, margin=15)

    # ── helpers ────────────────────────────────────────────────────────────

    def title(text):
        pdf.ln(5)
        pdf.set_font("Helvetica", "B", 12)
        pdf.set_text_color(30, 60, 120)
        pdf.cell(0, 8, text, new_x=NL, new_y=NR)
        pdf.set_draw_color(30, 60, 120)
        x0 = pdf.get_x()
        y0 = pdf.get_y()
        pdf.line(pdf.l_margin, y0, pdf.w - pdf.r_margin, y0)
        pdf.set_x(pdf.l_margin)
        pdf.ln(3)
        pdf.set_text_color(0, 0, 0)

    def para(text):
        pdf.set_font("Helvetica", "", 10)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(0, 6, text)
        pdf.ln(1)

    def bullet(text):
        pdf.set_font("Helvetica", "", 10)
        pdf.set_x(pdf.l_margin + 5)
        pdf.multi_cell(pdf.w - pdf.l_margin - pdf.r_margin - 5, 6, "- " + text)

    def kv(key, value):
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_x(pdf.l_margin)
        pdf.cell(60, 6, key, new_x=XPos.RIGHT, new_y=YPos.TOP)
        pdf.set_font("Helvetica", "", 10)
        pdf.multi_cell(0, 6, value)

    def table_row(cells, widths, bold=False, fill=False, fill_color=(245, 247, 255)):
        if fill:
            pdf.set_fill_color(*fill_color)
        pdf.set_font("Helvetica", "B" if bold else "", 10)
        for i, (cell, w) in enumerate(zip(cells, widths)):
            align = "C" if i > 0 else "L"
            pdf.cell(w, 7, cell, border=1, align=align,
                     fill=fill, new_x=XPos.RIGHT, new_y=YPos.TOP)
        pdf.ln(7)
        pdf.set_x(pdf.l_margin)

    # ── PAGE 1 ─────────────────────────────────────────────────────────────
    pdf.add_page()

    # Cover
    pdf.ln(6)
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(30, 60, 120)
    pdf.cell(0, 12, "Investment Policy Statement", align="C", new_x=NL, new_y=NR)

    pdf.set_font("Helvetica", "B", 12)
    pdf.set_text_color(60, 80, 140)
    pdf.cell(0, 7, "Meridian Wealth Partners", align="C", new_x=NL, new_y=NR)

    pdf.set_font("Helvetica", "", 10)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 6, "Prepared for: Alexander J. Thornton", align="C", new_x=NL, new_y=NR)
    pdf.cell(0, 6, "Effective Date: January 1, 2024   |   Review Cycle: Quarterly",
             align="C", new_x=NL, new_y=NR)
    pdf.ln(4)
    pdf.set_draw_color(30, 60, 120)
    pdf.set_line_width(0.5)
    pdf.line(pdf.l_margin, pdf.get_y(), pdf.w - pdf.r_margin, pdf.get_y())
    pdf.set_line_width(0.2)
    pdf.set_draw_color(0, 0, 0)
    pdf.ln(6)
    pdf.set_text_color(0, 0, 0)

    # 1. Introduction
    title("1.  Introduction and Purpose")
    para(
        "This Investment Policy Statement (IPS) establishes the framework governing "
        "the investment management of the Alexander J. Thornton Personal Investment "
        "Portfolio (the 'Portfolio'). It documents the investor's goals, risk tolerance, "
        "asset allocation targets, and compliance guidelines. All portfolio decisions must "
        "conform to this policy unless a formal written amendment is approved."
    )

    # 2. Investment Objectives
    title("2.  Investment Objectives")
    para("The Portfolio pursues the following primary objectives, in order of priority:")
    bullet(
        "Long-term capital growth: achieve annualized total returns exceeding broad "
        "equity benchmarks (e.g. S&P 500) on a rolling 5-year basis."
    )
    bullet(
        "Capital preservation: limit maximum drawdown to 25% in any 12-month period "
        "through diversification and position-sizing discipline."
    )
    bullet(
        "Income generation: maintain a dividend and distribution yield of at least "
        "1.5% per annum from equities and REIT holdings."
    )

    # 3. Risk Tolerance
    title("3.  Risk Tolerance")
    kv("Risk Profile:", "Moderate")
    para(
        "The investor accepts above-average short-term price volatility in exchange for "
        "superior long-term growth, but is unwilling to sustain concentrated losses in any "
        "single asset class. Leverage and derivatives are prohibited."
    )

    # 4. Target Asset Allocation
    title("4.  Target Asset Allocation")
    para(
        "The Portfolio shall maintain the target weights shown below. Allocations are "
        "reviewed every calendar quarter and rebalanced when any class drifts more than "
        "5 percentage points from its target (see Section 6)."
    )
    pdf.ln(2)

    widths = [100, 35, 35]
    pdf.set_x(pdf.l_margin)
    pdf.set_fill_color(30, 60, 120)
    pdf.set_text_color(255, 255, 255)
    table_row(["Asset Class", "Target", "Allowed Range"], widths, bold=True, fill=True,
              fill_color=(30, 60, 120))
    pdf.set_text_color(0, 0, 0)

    data = [
        ("Large Cap Equities (US & International)", "40%", "35% - 45%"),
        ("Mid Cap Equities",                        "20%", "15% - 25%"),
        ("Small Cap Equities",                      "10%", " 5% - 15%"),
        ("Real Estate Investment Trusts (REITs)",   "15%", "10% - 20%"),
        ("Fixed Income / Bonds",                    "15%", "10% - 20%"),
    ]
    for i, row in enumerate(data):
        fill_color = (240, 244, 255) if i % 2 == 0 else (252, 252, 255)
        table_row(row, widths, fill=True, fill_color=fill_color)

    # Total row
    pdf.set_text_color(0, 0, 0)
    table_row(["Total", "100%", ""], widths, bold=True, fill=True,
              fill_color=(220, 228, 245))
    pdf.ln(3)

    # 5. Sector Limits
    title("5.  Sector Concentration and Diversification")
    bullet(
        "Sector concentration limit: no single GICS sector may represent more than "
        "30% of total Portfolio market value at any time."
    )
    bullet(
        "Minimum diversification requirement: the Portfolio must hold positions in "
        "at least 6 distinct GICS sectors at all times."
    )
    bullet(
        "Single-issuer limit: no individual equity position may exceed 10% of total "
        "Portfolio market value at the time of purchase."
    )

    # ── PAGE 2 ─────────────────────────────────────────────────────────────
    pdf.add_page()

    # 6. Rebalancing
    title("6.  Rebalancing Policy")
    para(
        "Portfolio drift is reviewed at the end of each calendar quarter. "
        "A rebalance is triggered automatically when any asset class weight deviates "
        "by more than 5 percentage points from its target. Rebalancing transactions "
        "must be completed within 10 business days of the trigger date. "
        "Tax-loss harvesting opportunities should be evaluated before selling "
        "appreciated positions."
    )
    para("Rebalance trigger thresholds:")
    bullet("Large Cap Equities: rebalance if weight falls outside 35% - 45%")
    bullet("Mid Cap Equities: rebalance if weight falls outside 15% - 25%")
    bullet("Small Cap Equities: rebalance if weight falls outside 5% - 15%")
    bullet("REITs: rebalance if weight falls outside 10% - 20%")
    bullet("Fixed Income: rebalance if weight falls outside 10% - 20%")

    # 7. Restricted Investments
    title("7.  Restricted and Prohibited Investments")
    para(
        "The following investment categories are expressly prohibited regardless of "
        "expected return, analyst recommendation, or index membership:"
    )
    bullet(
        "Tobacco and tobacco-related product manufacturers "
        "(SIC industry codes 2100-2199)."
    )
    bullet(
        "Weapons and defense manufacturers whose primary revenue (over 50%) derives "
        "from the production of firearms, ammunition, or military armaments."
    )
    bullet("Leveraged or inverse ETFs and exchange-traded products.")
    bullet("Cryptocurrencies, digital asset funds, and NFT-related securities.")
    bullet("Margin borrowing and short-selling strategies.")

    # 8. Monitoring & Compliance
    title("8.  Monitoring and Compliance")
    para(
        "Portfolio holdings are monitored continuously for compliance with the sector "
        "concentration limit (Section 5) and the restricted investment list (Section 7). "
        "A formal compliance report is generated quarterly alongside the rebalancing review. "
        "Any breach must be remediated within 15 business days."
    )

    # 9. Review & Amendment
    title("9.  Policy Review and Amendment")
    para(
        "This IPS is reviewed annually, or following any material change in the investor's "
        "financial situation, investment objectives, or applicable regulations. Amendments "
        "require written approval from both the portfolio owner and the assigned investment "
        "advisor at Meridian Wealth Partners."
    )

    # 10. Acknowledgement
    title("10.  Acknowledgement")
    para(
        "By maintaining this portfolio under the above guidelines, the investor "
        "acknowledges having read, understood, and agreed to the terms set out in "
        "this Investment Policy Statement."
    )
    pdf.ln(10)

    # Signature lines
    pdf.set_font("Helvetica", "", 10)
    pdf.set_x(pdf.l_margin)
    pdf.cell(80, 6, "_" * 34, new_x=XPos.RIGHT, new_y=YPos.TOP)
    pdf.cell(10)
    pdf.cell(80, 6, "_" * 34, new_x=NL, new_y=NR)
    pdf.cell(80, 6, "Alexander J. Thornton  (Investor)", new_x=XPos.RIGHT, new_y=YPos.TOP)
    pdf.cell(10)
    pdf.cell(80, 6, "Portfolio Manager, Meridian Wealth", new_x=NL, new_y=NR)
    pdf.ln(4)
    pdf.cell(80, 6, "Date: ___________________", new_x=XPos.RIGHT, new_y=YPos.TOP)
    pdf.cell(10)
    pdf.cell(80, 6, "Date: ___________________", new_x=NL, new_y=NR)

    # Footer on each page
    for page in range(1, pdf.page + 1):
        pdf.page = page
        pdf.set_y(-12)
        pdf.set_font("Helvetica", "I", 8)
        pdf.set_text_color(150, 150, 150)
        pdf.cell(0, 6, f"Meridian Wealth Partners - Investment Policy Statement - Page {page} of 2",
                 align="C", new_x=NL, new_y=NR)

    pdf.output(OUT_PATH)
    size_kb = os.path.getsize(OUT_PATH) / 1024
    print(f"Created: {OUT_PATH}")
    print(f"Pages  : 2")
    print(f"Size   : {size_kb:.1f} KB")


if __name__ == "__main__":
    build()
