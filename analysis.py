"""
analysis.py
Runs sentiment scoring (VADER) and root-cause categorisation on the
synthetic customer feedback dataset, then produces summary charts and an
interactive dashboard.

Run: python analysis.py   (after generate_data.py)
"""
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

df = pd.read_csv("data/customer_feedback.csv", parse_dates=["date"])
df["month"] = df["date"].dt.to_period("M").astype(str)

analyzer = SentimentIntensityAnalyzer()
df["sentiment_compound"] = df["feedback_text"].apply(lambda t: analyzer.polarity_scores(t)["compound"])
df["sentiment_label"] = pd.cut(
    df["sentiment_compound"], bins=[-1.01, -0.05, 0.05, 1.01],
    labels=["Negative", "Neutral", "Positive"],
)

# ---------- Headline KPIs ----------
kpi_summary = {
    "total_feedback_items": int(len(df)),
    "avg_rating": round(float(df["rating"].mean()), 2),
    "pct_negative_sentiment": round(float((df["sentiment_label"] == "Negative").mean() * 100), 2),
    "pct_positive_sentiment": round(float((df["sentiment_label"] == "Positive").mean() * 100), 2),
    "overall_resolution_rate_pct": round(float(df["resolved"].mean() * 100), 2),
}
with open("kpi_summary.json", "w") as f:
    json.dump(kpi_summary, f, indent=2)
print(json.dumps(kpi_summary, indent=2))

# ---------- Root cause: negative feedback by product area ----------
negative = df[df["sentiment_label"] == "Negative"]
top_issues = negative["product_area"].value_counts()

# ---------- Resolution rate by product area ----------
resolution_by_area = df.groupby("product_area")["resolved"].mean().sort_values()

# ---------- Monthly sentiment trend ----------
monthly_sentiment = df.groupby("month")["sentiment_compound"].mean().reset_index()

# ================== Static charts ==================
plt.style.use("seaborn-v0_8-whitegrid")

fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(monthly_sentiment["month"], monthly_sentiment["sentiment_compound"], marker="o", color="#1F3864")
ax.axhline(0, color="grey", linestyle="--", linewidth=1)
ax.set_title("Average Monthly Sentiment Score")
ax.set_xticklabels(monthly_sentiment["month"], rotation=45, ha="right")
plt.tight_layout()
plt.savefig("charts/monthly_sentiment.png", dpi=140)
plt.close()

fig, ax = plt.subplots(figsize=(6, 4))
top_issues.plot(kind="barh", ax=ax, color="#8C1E1E")
ax.set_title("Negative Feedback by Product Area (Root Cause)")
ax.invert_yaxis()
plt.tight_layout()
plt.savefig("charts/top_issues.png", dpi=140)
plt.close()

fig, ax = plt.subplots(figsize=(6, 4))
(resolution_by_area * 100).plot(kind="barh", ax=ax, color="#2E5597")
ax.set_title("Resolution Rate by Product Area (%)")
plt.tight_layout()
plt.savefig("charts/resolution_by_area.png", dpi=140)
plt.close()

# ================== Interactive Plotly dashboard ==================
fig = make_subplots(
    rows=2, cols=2,
    subplot_titles=("Monthly Sentiment Trend", "Negative Feedback by Product Area",
                     "Resolution Rate by Product Area (%)", "Rating Distribution"),
)
fig.add_trace(go.Scatter(x=monthly_sentiment["month"], y=monthly_sentiment["sentiment_compound"],
                          mode="lines+markers", name="Sentiment"), row=1, col=1)
fig.add_trace(go.Bar(x=top_issues.values, y=top_issues.index, orientation="h",
                      marker_color="#8C1E1E", name="Negative feedback"), row=1, col=2)
fig.add_trace(go.Bar(x=(resolution_by_area.values * 100), y=resolution_by_area.index, orientation="h",
                      marker_color="#2E5597", name="Resolution rate"), row=2, col=1)
fig.add_trace(go.Histogram(x=df["rating"], marker_color="#B08B00", name="Rating"), row=2, col=2)

fig.update_layout(
    title_text=f"Customer Feedback Insights — {kpi_summary['total_feedback_items']:,} items | "
               f"Avg rating {kpi_summary['avg_rating']} | Negative sentiment "
               f"{kpi_summary['pct_negative_sentiment']}% | Resolution rate "
               f"{kpi_summary['overall_resolution_rate_pct']}%",
    showlegend=False, height=800, template="plotly_white",
)
fig.write_html("dashboard.html")
print("\nWrote charts/*.png and dashboard.html")
