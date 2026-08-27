"""
generate_data.py
Generates a synthetic customer-feedback dataset for a digital lending /
financial-services product, for the Customer Feedback Insights project.

IMPORTANT: All feedback text is synthetically assembled from templated
phrases with randomised variation. It does not represent any real
customer, employer, or company's data.
"""
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

RNG = np.random.default_rng(7)
N = 2000
start_date = datetime(2024, 9, 1)

CATEGORY_TEMPLATES = {
    "Application Process": [
        "The application process took much longer than I expected.",
        "I had to upload the same document three times, quite frustrating.",
        "Applying online was quick and straightforward, no complaints.",
        "The form kept timing out before I could finish it.",
    ],
    "Communication & Support": [
        "Nobody got back to me for two days after I called.",
        "The agent I spoke to was really helpful and explained everything clearly.",
        "I couldn't get a straight answer about why my application was delayed.",
        "Support was polite but it took a while to reach someone.",
    ],
    "Loan Terms & Pricing": [
        "The interest rate wasn't explained clearly upfront.",
        "Terms were clear and matched what I was told on the phone.",
        "I felt the fees weren't transparent until the final step.",
        "Repayment schedule was easy to understand.",
    ],
    "App / Technical Issue": [
        "The app crashed twice while I was checking my balance.",
        "Login kept failing even with the correct password.",
        "The website worked smoothly on both my phone and laptop.",
        "Uploading payslips through the app failed repeatedly.",
    ],
    "Repayment Experience": [
        "Setting up my repayment plan was simple and quick.",
        "I was charged a fee I wasn't expecting for early repayment.",
        "Reminder emails before payment dates were really useful.",
        "It was hard to find how to change my repayment date.",
    ],
    "Decision Outcome": [
        "I was declined but never told a clear reason why.",
        "Approval came through faster than I thought it would.",
        "I appreciated the clear explanation when my application was declined.",
        "The final decision letter was confusing and full of jargon.",
    ],
}

POSITIVE_HINTS = ["straightforward", "helpful", "quick", "easy", "clear", "smoothly", "appreciated", "useful"]
NEGATIVE_HINTS = ["frustrating", "confusing", "failed", "crashed", "declined", "delayed", "unexpected", "hard to"]

channels = ["Phone", "Web Chat", "Email", "App Review", "Survey"]

rows = []
for i in range(N):
    category = RNG.choice(list(CATEGORY_TEMPLATES.keys()))
    text = RNG.choice(CATEGORY_TEMPLATES[category])
    date = start_date + timedelta(days=int(RNG.integers(0, 720)))
    channel = RNG.choice(channels)

    is_positive = any(h in text for h in POSITIVE_HINTS)
    is_negative = any(h in text for h in NEGATIVE_HINTS)
    if is_positive and not is_negative:
        rating = int(RNG.choice([4, 5], p=[0.35, 0.65]))
    elif is_negative and not is_positive:
        rating = int(RNG.choice([1, 2, 3], p=[0.45, 0.35, 0.20]))
    else:
        rating = int(RNG.integers(2, 5))

    resolved = bool(RNG.random() < (0.82 if rating >= 4 else 0.55 if rating == 3 else 0.35))

    rows.append({
        "feedback_id": f"FB-{20000 + i}",
        "date": date.strftime("%Y-%m-%d"),
        "channel": channel,
        "product_area": category,
        "feedback_text": text,
        "rating": rating,
        "resolved": resolved,
    })

df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
df.to_csv("data/customer_feedback.csv", index=False)
print(f"Wrote {len(df)} rows to data/customer_feedback.csv")
print(df["product_area"].value_counts())
