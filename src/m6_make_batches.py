"""Milestone 6: split the 250-post sample into batches of 20 for Claude to read.

  python src/m6_make_batches.py            -> batch_01 ... batch_13 from data/clean/sample.csv
  python src/m6_make_batches.py reserve    -> next reserve batch: for each star, as many reserve
                                              posts (in fixed order) as group-A posts of that star
                                              are labelled not relevant and not yet replaced
Writes data/labels/<batch>_posts.csv. Never overwrites an existing batch file.
"""
import json
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
LAB = ROOT / "data" / "labels"
sample = pd.read_csv(ROOT / "data/clean/sample.csv", dtype=str).fillna("")
golden = set(pd.read_csv(ROOT / "data/golden/golden_selected.csv", dtype=str).post_id)
reserve = pd.read_csv(ROOT / "data/clean/sample_reserve_A.csv", dtype=str).fillna("")
COLS = ["post_id", "group", "golden", "source", "star", "text"]


def write(name, df):
    path = LAB / f"{name}_posts.csv"
    if path.exists():
        raise SystemExit(f"{path.name} exists; not overwriting.")
    df = df.copy()
    df["golden"] = df.post_id.isin(golden).map({True: "yes", False: "no"})
    df[COLS].to_csv(path, index=False)
    print("wrote", path.name, len(df), "posts")


def all_labels():
    labs = {}
    for f in sorted(LAB.glob("batch_*.jsonl")) + sorted(LAB.glob("reserve_*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if line.strip():
                l = json.loads(line)
                labs[l["id"]] = l
    return labs


if len(sys.argv) == 1:
    for i in range(0, len(sample), 20):
        write(f"batch_{i // 20 + 1:02d}", sample.iloc[i:i + 20])
else:
    labs = all_labels()
    used = set()
    for f in LAB.glob("reserve_*_posts.csv"):
        used |= set(pd.read_csv(f, dtype=str).post_id)
    # group-A posts in the pool so far: main sample A + reserve posts already drawn
    pool = pd.concat([sample[sample.group == "A: Play random"], reserve[reserve.post_id.isin(used)]])
    picks = []
    for star in ["1.0", "2.0", "3.0", "4.0", "5.0"]:
        p = pool[pool.star == star]
        missing = [x for x in p.post_id if x not in labs]
        if missing:
            raise SystemExit(f"star {star}: {len(missing)} posts not labelled yet")
        relevant = sum(labs[x]["relevant"] == "yes" for x in p.post_id)
        need = 26 - relevant
        left = reserve[(reserve.star == star) & ~reserve.post_id.isin(used)].sort_values(
            "order", key=lambda s: s.astype(int))
        if need > len(left):
            print(f"star {star}: needs {need}, only {len(left)} reserve posts left")
        picks.append(left.head(max(need, 0)))
    picks = pd.concat(picks)
    if picks.empty:
        print("no replacements needed")
    else:
        n = len(list(LAB.glob("reserve_*_posts.csv"))) + 1
        picks = picks.assign(group="A reserve")
        write(f"reserve_{n:02d}", picks)
