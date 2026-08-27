# Customer Feedback Insights

An NLP + analytics project that scores customer feedback for sentiment,
groups it into root-cause categories, and tracks resolution rates — the
kind of pipeline a customer operations or QA/compliance team could use to
spot recurring issues before they show up in complaints.

**Note on data:** the feedback text in this project is synthetically
generated from templated phrases with randomised variation
(`generate_data.py`). It is not real customer feedback from any company.

## Why this project

A recurring theme in customer operations roles is turning raw feedback
(support calls, app reviews, surveys) into a small number of clear,
actionable trends: what's driving negative sentiment, which product areas
need attention, and whether issues are actually getting resolved. This
project builds that pipeline end-to-end.

## What it does

1. `generate_data.py` — generates 2,000 synthetic feedback items across six
   product areas (application process, support, loan terms, technical
   issues, repayment, decision outcome), each with a channel, a 1–5 rating,
   and a resolved/unresolved flag.
2. `analysis.py` —
   - Scores each item's sentiment using **VADER** (rule-based sentiment
     analysis, no training data required).
   - Aggregates negative sentiment by product area to surface likely
     **root causes**.
   - Computes resolution rate by product area.
   - Produces `kpi_summary.json`, `charts/*.png`, and a standalone
     interactive `dashboard.html`.

## Sample output

![Monthly sentiment trend](charts/monthly_sentiment.png)
![Negative feedback by product area](charts/top_issues.png)
![Resolution rate by product area](charts/resolution_by_area.png)

## Tech stack

Python, pandas, VADER Sentiment, Matplotlib, Plotly.

## How to run

```bash
pip install -r requirements.txt
python generate_data.py
python analysis.py
```

Then open `dashboard.html` in any browser.

## Possible extensions

- Replace VADER with a fine-tuned transformer sentiment model for higher
  accuracy on domain-specific language.
- Add a weekly "trends and mitigation" auto-generated summary, similar to
  what a QA/compliance team would circulate to an operations manager.
- Track sentiment and resolution rate per agent/channel for coaching
  conversations.
