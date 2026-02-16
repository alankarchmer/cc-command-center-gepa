# CapEx Classifier Metric

DETERMINISTIC CHECKS:
- Output includes numeric maintenance CapEx estimate
- Output includes CapEx clarity (High/Medium/Low)
- Output identifies methods used
- Estimate is >0 and < total CapEx
- All four methods acknowledged

LLM-AS-JUDGE DIMENSIONS:
1. ESTIMATE ACCURACY (0-1, weight 2x)
2. METHOD SELECTION (0-1)
3. CLARITY RATING (0-1)
4. UNCERTAINTY ACKNOWLEDGMENT (0-1)

TEXTUAL FEEDBACK REQUIREMENT:
- Trace low scores to specific prompt instructions that caused misclassification.
