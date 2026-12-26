# Milestone 1: count reviews per app and star, and pick up to 60 reviews per app
# that the script marked shared_expense, with a fixed random seed, for Claude to read.
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SEED = 42

df = pd.read_csv(ROOT / "data/raw/three_app_reviews.csv", encoding="utf-8-sig")

counts = df.pivot_table(index="app", columns="star", values="id", aggfunc="size", fill_value=0)
counts["total"] = counts.sum(axis=1)
counts.to_csv(ROOT / "data/results/m1_counts_by_star.csv")
print(counts.to_string())

parts = []
for app, g in df[df["shared_expense"]].groupby("app"):
    parts.append(g.sample(n=min(60, len(g)), random_state=SEED))
sample = pd.concat(parts)[["app", "id", "star", "text", "shared_expense", "settling"]]
sample.to_csv(ROOT / "data/results/m1_sample_to_read.csv", index=False, encoding="utf-8-sig")
print("\nSample size per app:")
print(sample.groupby("app").size().to_string())
