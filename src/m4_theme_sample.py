# Milestone 4: draw posts for theme reading (seed 42). Splitwise only; no lending, no Google Pay, no other apps.
# YouTube: 50 random relevant splitting comments. Stores: candidates per star in read order (3x the target).
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parent.parent
d = pd.read_csv(ROOT / "data/clean/clean_posts.csv", encoding="utf-8-sig")
rel = pd.read_csv(ROOT / "data/results/m4_youtube_relevance.csv", encoding="utf-8-sig")
yt = d[d.post_id.isin(rel[rel.relevant == "yes"].post_id)].sample(n=50, random_state=42)
TARGET = {("Play Store", 1): 12, ("Play Store", 2): 12, ("Play Store", 3): 12, ("Play Store", 4): 10, ("Play Store", 5): 10,
          ("App Store", 1): 4, ("App Store", 2): 3, ("App Store", 3): 3, ("App Store", 4): 2, ("App Store", 5): 2}
parts = []
for (src, star), n in TARGET.items():
    pool = d[(d.source == src) & (d.star == star) & d.kept_by_filter]
    parts.append(pool.sample(n=min(3 * n, len(pool)), random_state=42).assign(target=n))
st = pd.concat(parts)
yt.assign(target=50)[["post_id", "source", "star", "text", "target"]].to_csv(ROOT / "data/results/m4_theme_candidates_youtube.csv", index=False, encoding="utf-8-sig")
st[["post_id", "source", "star", "text", "target"]].to_csv(ROOT / "data/results/m4_theme_candidates_store.csv", index=False, encoding="utf-8-sig")
print("YouTube:", len(yt), "| store candidates:", len(st))
