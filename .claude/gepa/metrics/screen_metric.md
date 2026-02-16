# Screen Metric

DETERMINISTIC CHECKS (hard pass/fail):
- Output contains table columns: Rank, Ticker, Company, Sector, MCF Yield, P/MCF, CapEx Clarity, Score
- MCF yield threshold used is >= 8%
- Results count is within expected range
- "Next steps" section exists
- Data source routing complies with Alpha Vantage quantitative rules

LLM-AS-JUDGE DIMENSIONS:
1. RECALL (0-1): Did output include known good candidates?
2. PRECISION (0-1): Are surfaced candidates likely to survive full research?
3. MCF ESTIMATE QUALITY (0-1): Are quick estimates close to four-method benchmark?
4. CAPEX CLARITY ACCURACY (0-1): Are clarity labels directionally correct?
5. FALSE POSITIVE AVOIDANCE (0-1): Were known false-positive patterns avoided?
6. ACTIONABILITY (0-1): Are next steps concrete and useful?

TEXTUAL FEEDBACK REQUIREMENT:
- For any dimension below 0.8, state what failed and which specific skill instruction should change.
