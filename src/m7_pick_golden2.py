"""Milestone 7: pick 10 new posts for the researcher's second test (seed 42).

Only posts nobody has labelled or read before:
  4 Play Store posts kept by the filter (4 different star ratings, random)
  3 store posts matching the whole-word settling words, not yet read (group B pool)
  3 relevant YouTube splitting comments not yet used (group C pool)
Writes data/golden/golden2_selected.csv (with post_id, for Claude) and
data/golden/golden2_to_label.csv (no IDs or group, for the web page).
Never overwrites.
"""
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data/golden/golden2_selected.csv"
if OUT.exists():
    raise SystemExit("already picked")

clean = pd.read_csv(ROOT / "data/clean/clean_posts.csv", dtype=str).fillna("")
draw = pd.read_csv(ROOT / "data/clean/m5_draw.csv", dtype=str)
theme = pd.read_csv(ROOT / "data/results/m4_theme_reading.csv", dtype=str)
relv = pd.read_csv(ROOT / "data/results/m4_youtube_relevance.csv", dtype=str)
b_check = pd.read_csv(ROOT / "data/results/m5_groupB_check.csv", dtype=str, encoding="utf-8-sig")

seen = set(theme[theme.status != "not_reached"].post_id) | set(draw[draw.group != "B candidate"].post_id)
seen |= set(b_check[b_check.confirmed != "not read"].post_id)  # group B candidates already read

a_pool = clean[(clean.source == "Play Store") & (clean.kept_by_filter == "True") & ~clean.post_id.isin(seen)
               & ~clean.post_id.isin(draw.post_id)]
stars = pd.Series(["1", "2", "3", "4", "5"]).sample(4, random_state=42).tolist()
a = pd.concat([a_pool[a_pool.star == s].sample(1, random_state=42) for s in stars])

b_pool = draw[(draw.group == "B candidate") & ~draw.post_id.isin(seen)]
b = clean[clean.post_id.isin(b_pool.sample(3, random_state=42).post_id)]

c_ids = relv[(relv.relevant == "yes") & ~relv.post_id.isin(seen)].post_id
c = clean[clean.post_id.isin(c_ids.sample(3, random_state=42))]

sel = pd.concat([a.assign(group="A"), b.assign(group="B"), c.assign(group="C")])
sel = sel.sample(frac=1, random_state=42).reset_index(drop=True)
sel.insert(0, "golden_id", [f"H{i:02d}" for i in range(1, 11)])
sel[["golden_id", "post_id", "group", "source", "star", "text"]].to_csv(OUT, index=False)
sel[["golden_id", "source", "star", "text"]].to_csv(ROOT / "data/golden/golden2_to_label.csv", index=False)
print(sel[["golden_id", "group", "source", "star"]].to_string(index=False))
