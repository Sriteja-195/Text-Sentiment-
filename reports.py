"""Summary calculations and chart creation."""
from collections import Counter
from datetime import datetime
import matplotlib.pyplot as plt

def sentiment_summary(records):
    counts = Counter(str(x.get("sentiment", "Neutral")) for x in records)
    total = len(records)
    p, n, z = counts["Positive"], counts["Negative"], counts["Neutral"]
    return {"total": total, "positive": p, "negative": n, "neutral": z,
            "positive_pct": round(p*100/total, 1) if total else 0,
            "negative_pct": round(n*100/total, 1) if total else 0,
            "neutral_pct": round(z*100/total, 1) if total else 0}

def create_sentiment_chart(records):
    s = sentiment_summary(records)
    labels, values = ["Positive", "Negative", "Neutral"], [s["positive"], s["negative"], s["neutral"]]
    fig, ax = plt.subplots(figsize=(6, 4), facecolor="white")
    if not sum(values):
        ax.text(.5, .5, "No reviews yet", ha="center", va="center")
        ax.axis("off")
    else:
        ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=90,
               wedgeprops={"width": .4, "edgecolor": "white", "linewidth": 2})
        ax.set_title("Sentiment distribution", pad=15, fontweight="bold")
    fig.tight_layout()
    return fig

def create_timeline_chart(records):
    fig, ax = plt.subplots(figsize=(6, 4), facecolor="white")
    counts = Counter()
    for item in records:
        try:
            day = datetime.strptime(str(item.get("date", ""))[:10], "%Y-%m-%d").date()
            counts[day] += 1
        except ValueError:
            continue
    if not counts:
        ax.text(.5, .5, "No activity data yet", ha="center", va="center")
        ax.axis("off")
    else:
        ordered = sorted(counts.items())
        ax.plot([str(d) for d, _ in ordered], [v for _, v in ordered], marker="o", linewidth=2.5)
        ax.fill_between(range(len(ordered)), [v for _, v in ordered], alpha=.12)
        ax.set_title("Review activity", pad=15, fontweight="bold")
        ax.set_ylabel("Reviews saved")
        ax.tick_params(axis="x", rotation=25, labelsize=8)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="y", alpha=.2)
    fig.tight_layout()
    return fig
