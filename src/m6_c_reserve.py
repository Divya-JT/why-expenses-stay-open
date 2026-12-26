"""label_v2: make YouTube replacement batches for group C (seed 42).

Pool: YouTube splitting comments Claude marked relevant in Milestone 4, never read
for themes, not in the sample, and not among the researcher's 10 new posts. Shuffled with
seed 42 and split into batches of 20 (data/labels/v2/c_reserve_XX_posts.csv).
Claude reads them in order and stops when group C is back near 60.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
V2 = ROOT / "data/labels/v2"
if list(V2.glob("c_reserve_*_posts.csv")):
    raise SystemExit("already made")
clean = pd.read_csv(ROOT / "data/clean/clean_posts.csv", dtype=str).fillna("")
relv = pd.read_csv(ROOT / "data/results/m4_youtube_relevance.csv", dtype=str)
theme = pd.read_csv(ROOT / "data/results/m4_theme_reading.csv", dtype=str)
sample = pd.read_csv(ROOT / "data/clean/sample.csv", dtype=str)
gold2 = pd.read_csv(ROOT / "data/golden/golden2_selected.csv", dtype=str)
excl = set(theme[theme.status != "not_reached"].post_id) | set(sample.post_id) | set(gold2.post_id)
ids = relv[(relv.relevant == "yes") & ~relv.post_id.isin(excl)].post_id
pool = clean[clean.post_id.isin(ids)].sample(frac=1, random_state=42)
pool = pool.assign(group="C reserve", golden="no")[["post_id", "group", "golden", "source", "star", "text"]]
for i in range(0, len(pool), 20):
    pool.iloc[i:i + 20].to_csv(V2 / f"c_reserve_{i // 20 + 1:02d}_posts.csv", index=False)
print("pool", len(pool), "->", (len(pool) + 19) // 20, "batches")
