"""Milestone 7, checks 1 and 2: compare labels in Python.

  python src/m7_compare.py self    -> Claude (locked labels) vs fresh subagent, 30 posts
  python src/m7_compare.py human1  -> Claude (locked labels) vs the researcher's 20 golden posts

Uses only the locked copy of Claude's labels. Never changes any label.
"""
import json
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_labels import problems  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "data" / "results"
LOCK = ROOT / "data" / "labels" / "locked" / "all_labels_v1_locked.jsonl"
claude = pd.DataFrame([json.loads(l) for l in LOCK.read_text(encoding="utf-8").splitlines()]).set_index("id")
posts = pd.concat([pd.read_csv(f, dtype=str) for f in (ROOT / "data" / "labels").glob("*_posts.csv")])
texts = dict(zip(posts.post_id, posts.text.fillna("")))


def norm(v):
    return " ".join(str(v).strip().lower().split()) if pd.notna(v) else ""


def compare(other, fields, name):
    rows, dis = [], []
    for f in fields:
        a = [norm(claude.loc[i, f]) for i in other.index]
        b = [norm(other.loc[i, f]) for i in other.index]
        agree = sum(x == y for x, y in zip(a, b))
        rows.append((f, agree, len(a)))
        for i, x, y in zip(other.index, a, b):
            if x != y:
                dis.append((i, f, claude.loc[i, f], other.loc[i, f]))
    t = pd.DataFrame(rows, columns=["field", "agree", "of"])
    t["agreement"] = t.agree.astype(str) + " of " + t["of"].astype(str)
    t.to_csv(RES / f"m7_{name}_agreement.csv", index=False)
    d = pd.DataFrame(dis, columns=["post_id", "field", "claude", "other"])
    d.to_csv(RES / f"m7_{name}_disagreements.csv", index=False)
    print(t[["field", "agreement"]].to_string(index=False))
    return t, d


mode = sys.argv[1]
if mode == "self":
    sub = [json.loads(l) for l in (ROOT / "data/m7_blind/subagent_labels.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    sub = pd.DataFrame(sub)
    print("subagent labels:", len(sub), "| unique ids:", sub.id.nunique())
    fails = {r["id"]: problems(r, texts.get(r["id"], "")) for r in sub.to_dict("records")}
    nfail = sum(bool(v) for v in fails.values())
    print("subagent labels failing check_labels rules:", nfail)
    for k, v in fails.items():
        if v:
            print("  ", k, "-", "; ".join(v))
    sub = sub.set_index("id")
    fields = ["relevant", "voice", "group_type", "role", "stuck_step", "main_reason",
              "second_reason", "speed", "how_settled", "confidence"]
    compare(sub, fields, "self")
    pd.DataFrame([(k, "; ".join(v)) for k, v in fails.items() if v],
                 columns=["post_id", "problem"]).to_csv(RES / "m7_self_subagent_check_fails.csv", index=False)
elif mode == "human1":
    hum = pd.read_csv(ROOT / "data/golden/golden_labels_human.csv", dtype=str)
    sel = pd.read_csv(ROOT / "data/golden/golden_selected.csv", dtype=str)
    hum = hum.merge(sel[["golden_id", "post_id"]], on="golden_id", how="left").set_index("post_id")
    assert hum.index.notna().all() and len(hum) == 20
    compare(hum, ["relevant", "main_reason", "stuck_step", "speed", "group_type"], "human1")
