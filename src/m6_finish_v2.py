"""label_v2: combine v2 labels, compare with locked v1, count, and lock v2.

Writes data/labels/v2/all_labels_v2.jsonl, a read-only locked copy with sha256,
data/results/m6_v2_counts.csv and data/results/m6_v1_v2_changes.csv.
"""
import hashlib
import json
import os
import stat
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
V2 = ROOT / "data/labels/v2"
RES = ROOT / "data/results"
LOCK1 = ROOT / "data/labels/locked/all_labels_v1_locked.jsonl"

rows = []
for f in sorted(V2.glob("batch_*.jsonl")) + sorted(V2.glob("reserve_*.jsonl")) + sorted(V2.glob("c_reserve_*.jsonl")):
    posts = pd.read_csv(V2 / (f.stem + "_posts.csv"), dtype=str).set_index("post_id")
    for line in f.read_text(encoding="utf-8").splitlines():
        lab = json.loads(line)
        lab.update(sample_group=posts.loc[lab["id"], "group"], star=posts.loc[lab["id"], "star"],
                   golden=posts.loc[lab["id"], "golden"], batch=f.stem)
        rows.append(lab)
v2 = pd.DataFrame(rows)
assert v2.id.is_unique
out = V2 / "all_labels_v2.jsonl"
out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
lock = ROOT / "data/labels/locked/all_labels_v2_locked.jsonl"
if lock.exists():
    raise SystemExit("v2 locked copy exists; not replacing")
lock.write_bytes(out.read_bytes())
os.chmod(lock, stat.S_IREAD)
(lock.with_suffix(".sha256")).write_text(hashlib.sha256(lock.read_bytes()).hexdigest() + f"  {lock.name}\n")

v1 = pd.DataFrame([json.loads(l) for l in LOCK1.read_text(encoding="utf-8").splitlines()]).set_index("id")
both = v2[v2.id.isin(v1.index)].set_index("id")
fields = ["relevant", "voice", "group_type", "role", "stuck_step", "main_reason", "second_reason",
          "speed", "how_settled", "confidence"]
ch = pd.DataFrame([(f, int((both[f] != v1.loc[both.index, f]).sum()), len(both)) for f in fields],
                  columns=["field", "changed", "of"])
any_change = int((both[fields] != v1.loc[both.index, fields]).any(axis=1).sum())
ch.loc[len(ch)] = ["any field", any_change, len(both)]
ch.to_csv(RES / "m6_v1_v2_changes.csv", index=False)

rel = v2[v2.relevant == "yes"]
A = v2.sample_group.isin(["A: Play random", "A reserve"])
B = v2.sample_group == "B: settling store"
Cg = v2.sample_group.isin(["C: YouTube", "C reserve"])
fails = pd.read_csv(RES / "m6_check_failures_v2.csv") if (RES / "m6_check_failures_v2.csv").exists() else pd.DataFrame(columns=["attempt"])
rej = pd.read_csv(ROOT / "data/labels/rejected.csv")
counts = [
    ("v2 labels saved", len(v2)),
    ("re-labelled v1 posts", len(both)),
    ("new YouTube replacement posts read", int((v2.sample_group == "C reserve").sum())),
    ("YouTube replacement posts relevant", int(((v2.sample_group == "C reserve") & (v2.relevant == "yes")).sum())),
    ("YouTube sample posts now not relevant", int(((v2.sample_group == "C: YouTube") & (v2.relevant == "no")).sum())),
    ("codebook example removed from pool (YS-00654)", 1),
    ("v2 check failures, attempt 1", int((fails.attempt == 1).sum())),
    ("v2 check failures, attempt 2", int((fails.attempt == 2).sum())),
    ("labels rejected", len(rej)),
    ("relevant yes", len(rel)),
    ("group A relevant", int((A & (v2.relevant == "yes")).sum())),
    ("group B relevant", int((B & (v2.relevant == "yes")).sum())),
    ("group C relevant", int((Cg & (v2.relevant == "yes")).sum())),
    ("main_reason Other (14), relevant", int((rel.main_reason == "14 Other").sum())),
    ("main_reason Other, % of relevant", round(100 * (rel.main_reason == "14 Other").mean(), 1)),
    ("main_reason not stated, relevant", int((rel.main_reason == "not stated").sum())),
    ("blocks_settling yes", int((rel.blocks_settling == "yes").sum())),
    ("blocks_settling no", int((rel.blocks_settling == "no").sum())),
    ("blocks_settling not stated", int((rel.blocks_settling == "not stated").sum())),
    ("speed stated (relevant)", int((rel.speed != "not stated").sum())),
]
c = pd.DataFrame(counts, columns=["measure", "count"])
c.to_csv(RES / "m6_v2_counts.csv", index=False)
print(c.to_string(index=False))
print("\nchanges v1 -> v2 (same posts):")
print(ch.to_string(index=False))
print("\nmain_reason v2 by group (relevant):")
print(pd.crosstab(rel.main_reason, rel.sample_group.str[:1]).to_string())
