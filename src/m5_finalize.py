# Milestone 5: final sample + golden 20 (seed 42).
# B: Claude read candidates in random order and confirmed which fit (about settling, owing or paying back);
#    candidates 0-96 were read; the confirmed ones are listed below.
import sys
from pathlib import Path
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
d = pd.read_csv(ROOT / "data/clean/m5_draw.csv", encoding="utf-8-sig")
B_FIT = [0,2,3,6,7,9,10,12,15,16,18,19,22,25,26,27,28,29,31,33,34,36,38,39,40,42,43,45,48,49,51,52,53,54,57,58,
         59,60,62,64,66,67,68,70,71,73,74,76,78,80,81,83,87,88,89,91,92,93,94,95]
B_READ = range(0, 97)
b = d[d.group == "B candidate"].copy()
b["confirmed"] = b["order"].map(lambda o: "yes" if o in B_FIT else ("no" if o in B_READ else "not read"))
b[["order", "post_id", "source", "star", "confirmed"]].to_csv(ROOT / "data/results/m5_groupB_check.csv", index=False, encoding="utf-8-sig")
B = b[b.confirmed == "yes"].assign(group="B: settling store")
A = d[d.group == "A: Play random"]
C = d[d.group == "C: YouTube"]
sample = pd.concat([A, B, C])[["group", "post_id", "source", "star", "date", "text"]].reset_index(drop=True)
sample.to_csv(ROOT / "data/clean/sample.csv", index=False, encoding="utf-8-sig")
d[d.group == "A reserve"][["group", "order", "post_id", "source", "star", "date", "text"]].to_csv(
    ROOT / "data/clean/sample_reserve_A.csv", index=False, encoding="utf-8-sig")
print(sample.groupby(["group", "source"]).size().to_string())
print("B read:", len(B_READ), "| confirmed:", len(B), "| App Store in B:", (B.source == "App Store").sum())

# golden 20: A 7 (stars 1..5 once, then 2 more random), B 7, C 6
a = sample[sample.group.str.startswith("A")]
ga = pd.concat([a[a.star == s].sample(n=1, random_state=42) for s in [1, 2, 3, 4, 5]])
ga = pd.concat([ga, a.drop(ga.index).sample(n=2, random_state=42)])
gb = sample[sample.group.str.startswith("B")].sample(n=7, random_state=42)
gc = sample[sample.group.str.startswith("C")].sample(n=6, random_state=42)
g = pd.concat([ga, gb, gc]).sample(frac=1, random_state=42).reset_index(drop=True)
g.insert(0, "golden_id", [f"G{i+1:02d}" for i in range(len(g))])
g[["golden_id", "post_id", "group", "source", "star", "text"]].to_csv(ROOT / "data/golden/golden_selected.csv", index=False, encoding="utf-8-sig")
for _, r in g.iterrows(): print(r.golden_id, r.group[:1], r.source[:7], r.star, "|", r.text.replace("\n", " "))
