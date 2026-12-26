# Milestone 5: draw the sample (seed 42). Splitwise only: no lending, no Google Pay, no other apps.
# Leaves out every post read during theme reading (m4_theme_reading.csv, all statuses except not_reached).
# A: Play Store random, 26 per star (+10 reserve per star, used in order only if a post turns out not relevant).
# B: store candidates matching whole words about settling/owing/paying back, random order, for Claude to confirm.
# C: YouTube splitting comments marked relevant, 60 random.
import re, sys
from pathlib import Path
import pandas as pd
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parent.parent
d = pd.read_csv(ROOT / "data/clean/clean_posts.csv", encoding="utf-8-sig")
tr = pd.read_csv(ROOT / "data/results/m4_theme_reading.csv", encoding="utf-8-sig")
read_before = set(tr[tr.status != "not_reached"].post_id)
d = d[~d.post_id.isin(read_before)]

play = d[(d.source == "Play Store") & d.kept_by_filter]
A = []
for star in [1, 2, 3, 4, 5]:
    s = play[play.star == star].sample(n=36, random_state=42).reset_index(drop=True)
    s["group"] = ["A: Play random"] * 26 + ["A reserve"] * 10
    s["order"] = range(len(s))
    A.append(s)
A = pd.concat(A)

SETTLE_WORDS = re.compile(r"\b(?:settle|settles|settled|settling|settlement|settle up|owe|owes|owed|owing|"
                          r"pay(?:s|ing)? (?:me |us |them |him |her |you )?back|paid (?:me |us |them |him |her |you )?back|"
                          r"repay|repaid|unpaid|not paid|mark(?:ed)? (?:it )?(?:as )?paid|dues?|pending|remind(?:er|ers|ing)?|"
                          r"udhar|udhaar|hisab|hisaab)\b", re.I)
store = d[d.source.isin(["Play Store", "App Store"]) & ~d.post_id.isin(A.post_id)]
B = store[store.text.str.contains(SETTLE_WORDS)].sample(frac=1, random_state=42).reset_index(drop=True)
B["group"], B["order"] = "B candidate", range(len(B))

rel = pd.read_csv(ROOT / "data/results/m4_youtube_relevance.csv", encoding="utf-8-sig")
yt = d[d.post_id.isin(rel[rel.relevant == "yes"].post_id)]
C = yt.sample(n=60, random_state=42).assign(group="C: YouTube")
C["order"] = range(len(C))

cols = ["group", "order", "post_id", "source", "star", "date", "text"]
pd.concat([A, B, C])[cols].to_csv(ROOT / "data/clean/m5_draw.csv", index=False, encoding="utf-8-sig")
print("A drawn:", (A.group == "A: Play random").sum(), "+ reserve", (A.group == "A reserve").sum())
print("B candidates (whole-word matches):", len(B), "| by source:", B.source.value_counts().to_dict())
print("C:", len(C), "of", len(yt), "available")
