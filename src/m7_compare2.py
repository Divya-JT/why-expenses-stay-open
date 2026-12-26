"""Milestone 7: researcher test 2 (10 new posts, label_v2) next to test 1 (20 posts, label_v1).

Rule (from the researcher): when the researcher said "not relevant",
only the relevant field is compared for that post.
Reads only locked Claude labels. Changes no label.
Writes data/results/m7_human_agreement_table.csv and m7_human2_disagreements.csv.
"""
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "data/results"
G = ROOT / "data/golden"


def load(p):
    return pd.DataFrame([json.loads(l) for l in Path(p).read_text(encoding="utf-8").splitlines()]).set_index("id")


def norm(v):
    return " ".join(str(v).strip().lower().split()) if pd.notna(v) else ""


def compare(claude, human, fields):
    res, dis = {}, []
    for f in fields:
        ids = human.index if f == "relevant" else human.index[human.relevant.map(norm) != "no"]
        ok = [norm(claude.loc[i, f]) == norm(human.loc[i, f]) for i in ids]
        res[f] = (sum(ok), len(ids))
        dis += [(i, f, human.loc[i, f], claude.loc[i, f]) for i, o in zip(ids, ok) if not o]
    return res, dis


# test 1: 20 posts, Claude v1 (locked) vs first human labels
h1 = pd.read_csv(G / "golden_labels_human.csv", dtype=str).merge(
    pd.read_csv(G / "golden_selected.csv", dtype=str)[["golden_id", "post_id"]], on="golden_id").set_index("post_id")
c1 = load(ROOT / "data/labels/locked/all_labels_v1_locked.jsonl")
f1 = ["relevant", "main_reason", "stuck_step", "speed", "group_type"]
r1, _ = compare(c1, h1, f1)

# test 2: 10 new posts, Claude v2 (locked) vs human labels 2
sel2 = pd.read_csv(G / "golden2_selected.csv", dtype=str)
h2 = pd.read_csv(G / "golden_labels_human_2.csv", dtype=str, encoding="utf-8-sig")
h2 = h2.merge(sel2[["golden_id", "post_id", "text"]], on="golden_id").set_index("post_id")
assert len(h2) == 10
c2 = load(ROOT / "data/labels/locked/golden2_v2_locked.jsonl")
f2 = f1 + ["blocks_settling"]
r2, d2 = compare(c2, h2, f2)

rows = []
for f in f2:
    t1 = f"{r1[f][0]} of {r1[f][1]}" if f in r1 else "not in test 1"
    rows.append((f, t1, f"{r2[f][0]} of {r2[f][1]}"))
t = pd.DataFrame(rows, columns=["field", "test 1: 20 posts, label_v1", "test 2: 10 new posts, label_v2"])
t.to_csv(RES / "m7_human_agreement_table.csv", index=False)
d = pd.DataFrame(d2, columns=["post_id", "field", "human_evaluator", "claude"])
d.insert(0, "golden_id", d.post_id.map(h2.golden_id))
d["post_text"] = d.post_id.map(h2.text)
d.to_csv(RES / "m7_human2_disagreements.csv", index=False)
print(t.to_string(index=False))
print()
print(d.drop(columns="post_text").to_string(index=False))
