# Milestone 1: build the comparison table. Script counts come from the full CSV.
# Claude's reading counts come from data/results/m1_claude_reading.csv (one row per sampled review).
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT / "data/raw/three_app_reviews.csv", encoding="utf-8-sig")
sample = pd.read_csv(ROOT / "data/results/m1_sample_to_read.csv", encoding="utf-8-sig").reset_index(drop=True)
reading = pd.read_csv(ROOT / "data/results/m1_claude_reading.csv")
assert len(reading) == len(sample) and list(reading["row"]) == list(range(len(sample)))
s = sample.join(reading.drop(columns="row"))

out = df.groupby("app").agg(reviews_collected=("id", "size"),
                            script_shared=("shared_expense", "sum"),
                            script_settling=("settling", "sum"))
out["script_shared_%"] = (100 * out["script_shared"] / out["reviews_collected"]).round(1)
g = s.groupby("app")
out["sample_read"] = g.size()
out["claude_really_shared"] = g["really_shared"].apply(lambda x: (x == "yes").sum())
out["claude_about_settling"] = g["about_settling"].apply(lambda x: (x == "yes").sum())
out["script_settling_in_sample"] = g["settling"].sum()
# agreement on settling between script flag and Claude's reading, within the sample
s["agree"] = s["settling"] == (s["about_settling"] == "yes")
out["settling_agree_in_sample"] = s.groupby("app")["agree"].sum()
out = out.loc[["Splitwise", "Google Pay", "PhonePe"]]
out.to_csv(ROOT / "data/results/m1_comparison.csv")
print(out.T.to_string())
