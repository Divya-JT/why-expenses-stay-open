# Milestone 3: Splitwise reviews by year (all, script-flagged shared expense, script-flagged settling).
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_csv(ROOT / "data/raw/three_app_reviews.csv", encoding="utf-8-sig")
sw = df[df["app"] == "Splitwise"].copy()
sw["year"] = sw["date"].str[:4].astype(int)
t = sw.groupby("year").agg(all_reviews=("id", "size"), shared_expense=("shared_expense", "sum"),
                           settling=("settling", "sum"))
t["shared_cumulative_from_newest"] = t["shared_expense"][::-1].cumsum()[::-1]
t.to_csv(ROOT / "data/results/m3_splitwise_by_year.csv")
print(t.to_string())
# star mix of shared-expense reviews by year, to see if the cap per star distorts years
print(pd.crosstab(sw[sw.shared_expense]["year"], sw[sw.shared_expense]["star"]).to_string())
